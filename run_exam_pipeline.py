import json

from pathlib import Path

from src.pipeline.pipeline_manager import (
    PipelineManager,
)

from src.ingestion.file_to_images import (
    FileToImagesConverter,
)

from src.vlm.exam_question_extractor import (
    ExamQuestionExtractor,
)

from src.vlm.doctor_style_analyzer import (
    DoctorStyleAnalyzer,
)

API_KEY = "RZlDwI858cUwDn81lTNqoPPilM0SBYxI"

# أضف ملفات الامتحانات هنا (PDF أو صور)
EXAM_FILES = [
    "exam1.pdf",
    # "exam2.pdf",
]
# 0951742205
def main():

    manager = PipelineManager()

    all_questions = []

    # =====================================================
    # PROCESS EACH EXAM FILE
    # =====================================================

    for exam_file in EXAM_FILES:

        print(f"\n{'='*50}")
        print(f"Processing: {exam_file}")
        print(f"{'='*50}")

        document_id = Path(exam_file).stem

        paths = manager.create_run_directory(
            exam_file
        )

        pages_dir = paths["pages_dir"]

        knowledge_dir = paths["knowledge_dir"]

        # --- FILE → IMAGES ---

        print("\n1) Converting to images...")

        converter = FileToImagesConverter()

        images = converter.convert(
            exam_file,
            str(pages_dir),
        )
        if len(images) > 0:
            images = images[:-1]

        print(f"   {len(images)} pages")

        # --- EXTRACT QUESTIONS ---

        print("\n2) Extracting questions...")

        extractor = ExamQuestionExtractor(
            API_KEY
        )

        exam_data = (
            extractor.extract_from_document(
                image_paths=images,
                document_id=document_id,
            )
        )

        print(
            f"   Found "
            f"{exam_data['total_questions']} "
            f"questions"
        )

        extractor.save(
            exam_data,
            knowledge_dir / "exam_questions.json",
        )

        all_questions.extend(
            exam_data["questions"]
        )

    # =====================================================
    # MERGE ALL EXAMS
    # =====================================================

    print(f"\n{'='*50}")
    print("Merging all exams...")

    merged = {
        "document_id": "all_exams",
        "total_questions": len(all_questions),
        "questions": all_questions,
    }

    output_dir = Path("output")
    output_dir.mkdir(
        parents=True, exist_ok=True
    )

    merged_output = (
        output_dir / "all_exam_questions.json"
    )

    with open(
        merged_output, "w", encoding="utf-8"
    ) as f:
        json.dump(
            merged, f,
            ensure_ascii=False, indent=2,
        )

    print(
        f"Total questions: {len(all_questions)}"
    )

    # =====================================================
    # DOCTOR STYLE ANALYSIS
    # =====================================================

    print("\n3) Analyzing doctor style...")

    analyzer = DoctorStyleAnalyzer(API_KEY)

    style_profile = analyzer.analyze(merged)

    profile_output = (
        output_dir / "doctor_style_profile.json"
    )

    analyzer.save(style_profile, profile_output)

    print(
        f"\nStyle Profile:"
        f"\n  Questions analyzed : "
        f"{style_profile['total_questions_analyzed']}"
        f"\n  Language style     : "
        f"{style_profile.get('language_style', '')}"
        f"\n  Top verbs          : "
        f"{', '.join(style_profile.get('top_action_verbs', [])[:5])}"
    )

    print("\n✓ Done")
    print(f"  → {merged_output}")
    print(f"  → {profile_output}")


if __name__ == "__main__":

    main()