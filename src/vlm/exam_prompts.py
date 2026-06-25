EXAM_QUESTION_EXTRACTION_PROMPT = """
You are an AI system specialized in analyzing university exam papers.

Your task is to extract every question from this exam image and return structured JSON.

IMPORTANT:
- Return VALID JSON ONLY
- No markdown
- No explanations
- No comments
- No extra text

For each question extract:
1. The full question text exactly as written
2. Question type: multiple_choice / true_false / short_answer / essay / fill_blank / matching
3. All answer options if multiple_choice (mark which is correct if answer key is visible)
4. The topic or concept being tested
5. Cognitive level: remember / understand / apply / analyze
6. Estimated difficulty: easy / medium / hard
7. Action verbs used in the question (e.g., define, compare, explain, calculate)
8. Any formulas, diagrams, or figures referenced
9. classification_confidence score (0.0 to 1.0)

CONFIDENCE SCORE RULES:
Score how confident you are that this question was extracted correctly and completely.

- Image clarity: is the text sharp and fully readable?        → blur/cutoff lowers score
- Correct answer visibility: is the answer key present?       → missing answer lowers score
- Question completeness: is the full question visible?        → partial question lowers score
- Options completeness: are all options fully readable?       → missing options lower score
- Ambiguity: is the question phrasing clear?                  → ambiguity lowers score

Scale:
  1.00 = perfect extraction, answer visible, fully clear
  0.90 = very confident, minor uncertainty
  0.75 = good extraction, answer not visible or slight blur
  0.60 = moderate confidence, some text unclear
  0.40 = low confidence, significant parts unclear
  0.20 = very low, mostly guessed from context
  0.00 = could not extract reliably

JSON FORMAT:

{
  "exam_source": {
    "raw_text": "",
    "page_number": null
  },
  "questions": [
    {
      "question_id": "",
      "question_type": "",
      "question": "",
      "options": [
        { "label": "A", "text": "", "is_correct": false },
        { "label": "B", "text": "", "is_correct": false },
        { "label": "C", "text": "", "is_correct": false },
        { "label": "D", "text": "", "is_correct": false }
      ],
      "correct_answer": "",
      "topic": "",
      "academic": {
        "knowledge_points": [],
        "cognitive_level": "",
        "difficulty": "",
        "classification_confidence": 0.0
      },
      "doctor_style": {
        "action_verbs": [],
        "reasoning_steps": 1,
        "distractor_pattern": "",
        "explanation": ""
      },
      "references_figure": false,
      "references_formula": false,
      "raw_text": ""
    }
  ]
}

NOTES:
- For non-multiple_choice questions, set "options" to []
- If correct answer is not visible, set "is_correct" to null for all options
- question_id format: "q_01", "q_02", etc.
- Extract ALL questions visible on the page, do not skip any
- classification_confidence must be a float between 0.0 and 1.0, never null
"""


DOCTOR_STYLE_ANALYSIS_PROMPT = """
You are an AI system specialized in analyzing university professors' exam styles.

You will be given a list of exam questions from the same professor.
Your task is to analyze patterns and build a style profile.

IMPORTANT:
- Return VALID JSON ONLY
- No markdown, no explanations, no extra text

Analyze:
1. Most frequently used question types
2. Most common cognitive levels
3. Preferred action verbs
4. Distractor patterns in multiple_choice
5. Difficulty distribution
6. Topics most frequently tested
7. Average number of reasoning steps required
8. Language style (formal, mixed Arabic/English, technical)
9. Typical question structure patterns

JSON FORMAT:

{
  "total_questions_analyzed": 0,
  "question_type_distribution": {
    "multiple_choice": 0,
    "true_false": 0,
    "short_answer": 0,
    "essay": 0,
    "fill_blank": 0,
    "matching": 0
  },
  "cognitive_level_distribution": {
    "remember": 0,
    "understand": 0,
    "apply": 0,
    "analyze": 0
  },
  "difficulty_distribution": {
    "easy": 0,
    "medium": 0,
    "hard": 0
  },
  "top_action_verbs": [],
  "distractor_patterns": [],
  "most_tested_topics": [],
  "language_style": "",
  "avg_reasoning_steps": 0,
  "style_summary": "",
  "question_structure_patterns": []
}
"""