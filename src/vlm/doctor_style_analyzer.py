import json
import re
from collections import Counter

from src.vlm.mistral_client import (
    VisionMistralClient,
)

from src.vlm.exam_prompts import (
    DOCTOR_STYLE_ANALYSIS_PROMPT,
)


class DoctorStyleAnalyzer:

    def __init__(self, api_key):

        self.client = VisionMistralClient(
            api_key
        )

    # =====================================================
    # MAIN
    # =====================================================

    def analyze(self, exam_questions_data):

        questions = exam_questions_data.get(
            "questions", []
        )

        if not questions:
            return self._empty_profile()

        local_stats = (
            self._compute_local_stats(
                questions
            )
        )

        vlm_analysis = (
            self._run_vlm_analysis(
                questions
            )
        )

        return self._merge(
            local_stats,
            vlm_analysis,
            exam_questions_data,
        )

    # =====================================================
    # LOCAL STATS
    # =====================================================

    def _compute_local_stats(
        self, questions
    ):

        q_types = Counter()
        cog_levels = Counter()
        difficulties = Counter()
        action_verbs = Counter()
        topics = Counter()

        for q in questions:

            q_types[
                q.get("question_type", "unknown")
            ] += 1

            academic = q.get("academic", {})

            cog_levels[
                academic.get(
                    "cognitive_level", "unknown"
                )
            ] += 1

            difficulties[
                academic.get(
                    "difficulty", "unknown"
                )
            ] += 1

            for verb in (
                q.get("doctor_style", {})
                .get("action_verbs", [])
            ):
                action_verbs[verb] += 1

            topic = q.get("topic", "")
            if topic:
                topics[topic] += 1

            for kp in academic.get(
                "knowledge_points", []
            ):
                topics[kp] += 1

        return {
            "question_type_distribution": dict(
                q_types
            ),
            "cognitive_level_distribution": dict(
                cog_levels
            ),
            "difficulty_distribution": dict(
                difficulties
            ),
            "top_action_verbs": [
                v for v, _ in
                action_verbs.most_common(10)
            ],
            "most_tested_topics": [
                t for t, _ in
                topics.most_common(10)
            ],
        }

    # =====================================================
    # VLM ANALYSIS
    # =====================================================

    def _run_vlm_analysis(self, questions):

        questions_text = (
            self._questions_to_text(questions)
        )

        prompt = (
            DOCTOR_STYLE_ANALYSIS_PROMPT
            + "\n\nQUESTIONS TO ANALYZE:\n"
            + questions_text
        )

        try:

            response = (
                self.client.client.chat.complete(
                    model=self.client.model,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt,
                        }
                    ],
                )
            )

            raw = (
                response.choices[0]
                .message.content
            )

            return json.loads(
                self._clean_json(raw)
            )

        except Exception as e:

            return {"vlm_error": str(e)}

    def _questions_to_text(self, questions):

        lines = []

        for i, q in enumerate(
            questions, start=1
        ):

            academic = q.get("academic", {})

            line = (
                f"Q{i} "
                f"[{q.get('question_type','')}] "
                f"[{academic.get('cognitive_level','')}] "
                f"[{academic.get('difficulty','')}]: "
                f"{q.get('question','')}"
            )

            for opt in q.get("options", []):
                correct = (
                    " ✓"
                    if opt.get("is_correct")
                    else ""
                )
                line += (
                    f"\n  {opt.get('label','')}) "
                    f"{opt.get('text','')}"
                    f"{correct}"
                )

            lines.append(line)

        return "\n\n".join(lines)

    # =====================================================
    # MERGE
    # =====================================================

    def _merge(
        self,
        local_stats,
        vlm_analysis,
        original_data,
    ):

        profile = {
            "document_ids": [
                original_data.get(
                    "document_id", ""
                )
            ],
            "total_questions_analyzed": (
                original_data.get(
                    "total_questions", 0
                )
            ),
        }

        profile.update(local_stats)

        for key in [
            "distractor_patterns",
            "language_style",
            "avg_reasoning_steps",
            "style_summary",
            "question_structure_patterns",
        ]:
            profile[key] = vlm_analysis.get(
                key,
                "" if key in [
                    "language_style",
                    "style_summary",
                ] else (
                    0 if key == "avg_reasoning_steps"
                    else []
                ),
            )

        return profile

    # =====================================================
    # HELPERS
    # =====================================================

    def _empty_profile(self):

        return {
            "total_questions_analyzed": 0,
            "question_type_distribution": {},
            "cognitive_level_distribution": {},
            "difficulty_distribution": {},
            "top_action_verbs": [],
            "most_tested_topics": [],
            "distractor_patterns": [],
            "language_style": "",
            "avg_reasoning_steps": 0,
            "style_summary": "",
            "question_structure_patterns": [],
        }

    def _clean_json(self, text):

        text = text.strip()
        text = re.sub(r"^```json", "", text)
        text = re.sub(r"```$", "", text)

        return text.strip()

    # =====================================================
    # SAVE
    # =====================================================

    def save(self, data, output_path):

        with open(
            output_path,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                data,
                f,
                ensure_ascii=False,
                indent=2,
            )