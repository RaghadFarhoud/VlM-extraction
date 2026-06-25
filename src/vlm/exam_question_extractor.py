import json
import re
import uuid

from src.vlm.mistral_client import (
    VisionMistralClient,
)

from src.vlm.exam_prompts import (
    EXAM_QUESTION_EXTRACTION_PROMPT,
)


class ExamQuestionExtractor:

    def __init__(self, api_key):

        self.client = VisionMistralClient(
            api_key
        )

    # =====================================================
    # EXTRACT FROM SINGLE IMAGE
    # =====================================================

    def extract_from_image(
        self,
        image_path,
        document_id,
        page_number,
    ):

        response = self.client.ask_image(
            image_path=image_path,
            prompt=EXAM_QUESTION_EXTRACTION_PROMPT,
        )

        cleaned = self._clean_json_response(
            response
        )

        try:
            data = json.loads(cleaned)

        except Exception:
            data = {
                "parse_error": True,
                "raw_response": response,
                "questions": [],
            }

        questions = data.get(
            "questions",
            [],
        )

        enriched = []

        for q in questions:

            enriched.append(
                self._enrich_question(
                    q,
                    document_id,
                    page_number,
                )
            )

        data["questions"] = enriched

        return data

    # =====================================================
    # EXTRACT FROM FULL DOCUMENT
    # =====================================================

    def extract_from_document(
        self,
        image_paths,
        document_id,
    ):

        all_questions = []

        pages_data = []

        for i, image_path in enumerate(
            image_paths,
            start=1,
        ):

            print(
                f"  Extracting page {i}..."
            )

            page_data = (
                self.extract_from_image(
                    image_path=image_path,
                    document_id=document_id,
                    page_number=i,
                )
            )

            pages_data.append(page_data)

            all_questions.extend(
                page_data.get(
                    "questions",
                    [],
                )
            )

        all_questions = (
            self._renumber_questions(
                all_questions
            )
        )

        return {
            "document_id": document_id,
            "total_pages": len(image_paths),
            "total_questions": len(
                all_questions
            ),
            "questions": all_questions,
            "pages_raw": pages_data,
        }

    # =====================================================
    # ENRICH
    # =====================================================

    def _enrich_question(
        self,
        question,
        document_id,
        page_number,
    ):

        # Unique ID
        question["question_id"] = (
            "q_" + str(uuid.uuid4())[:8]
        )

        # Source
        question["source"] = {
            "document_id": document_id,
            "page": page_number,
        }

        # Clamp classification_confidence
        academic = question.get(
            "academic", {}
        )

        academic["classification_confidence"] = (
            self._parse_confidence(
                academic.get(
                    "classification_confidence",
                    0.0,
                )
            )
        )

        question["academic"] = academic

        # Embedding text
        question["embedding_text"] = (
            self._build_embedding_text(
                question
            )
        )

        return question

    # =====================================================
    # EMBEDDING TEXT
    # =====================================================

    def _build_embedding_text(
        self,
        question,
    ):

        parts = [
            question.get("question", ""),
        ]

        for opt in question.get(
            "options", []
        ):
            parts.append(
                f"{opt.get('label', '')}: "
                f"{opt.get('text', '')}"
            )

        topic = question.get("topic", "")

        if topic:
            parts.append(f"Topic: {topic}")

        kp = (
            question
            .get("academic", {})
            .get("knowledge_points", [])
        )

        if kp:
            parts.append(
                "Concepts: " + ", ".join(kp)
            )

        return " | ".join(
            p for p in parts if p
        )

    # =====================================================
    # HELPERS
    # =====================================================

    def _parse_confidence(self, raw):

        try:
            value = float(raw)
        except (TypeError, ValueError):
            return 0.0

        return round(
            max(0.0, min(1.0, value)), 2
        )

    def _renumber_questions(
        self, questions
    ):

        for i, q in enumerate(
            questions, start=1
        ):
            q["question_id"] = (
                f"q_{str(i).zfill(3)}_"
                + str(uuid.uuid4())[:4]
            )

        return questions

    def _clean_json_response(self, text):

        text = text.strip()

        text = re.sub(
            r"^```json", "", text
        )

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