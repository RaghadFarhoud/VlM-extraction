import json

from pathlib import Path

from src.pipeline.pipeline_manager import (
    PipelineManager,
)

from src.ingestion.file_to_images import (
    FileToImagesConverter,
)

from src.vlm.educational_page_extractor import (
    EducationalPageExtractor,
)
from src.generators.rag_generator import (
    RagGenerator,
)
from src.normalization.knowledge_chunker import (
    KnowledgeChunker,
)
from src.generators.lecture_content_extractor import (
    LectureContentExtractor,
)

# from src.vlm.exam_question_extractor import (
#     ExamQuestionExtractor,
# )

API_KEY = "RZlDwI858cUwDn81lTNqoPPilM0SBYxI"

FILE_PATH = "lecture8.pdf"


def main():

    # =====================================================
    # CREATE RUN DIRECTORIES
    # =====================================================

    manager = PipelineManager()

    paths = manager.create_run_directory(
        FILE_PATH
    )

    run_dir = paths["run_dir"]

    pages_dir = paths["pages_dir"]

    semantic_dir = paths["semantic_dir"]

    knowledge_dir = paths["knowledge_dir"]

    print(f"\nRun Directory:")
    print(run_dir)

    # =====================================================
    # PDF → IMAGES
    # =====================================================

    print("\n1) Converting PDF to images...")

    converter = FileToImagesConverter()

    images = converter.convert(
        FILE_PATH,
        str(pages_dir),
    )

    print(f"Generated {len(images)} pages")

    # =====================================================
    # VLM SEMANTIC EXTRACTION
    # =====================================================

    print("\n2) Extracting semantic JSON...")

    extractor = EducationalPageExtractor(
        API_KEY
    )

    lecture_pages = []

    for i, image_path in enumerate(
        images,
        start=1,
    ):

        print(f"Processing page {i}")

        page_json = extractor.extract_page(
            image_path=image_path,
            page_number=i,
        )

        lecture_pages.append(
            page_json
        )

        # حفظ page منفصلة
        page_output = (
            semantic_dir /
            f"page_{i}.json"
        )

        with open(
            page_output,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                page_json,
                f,
                ensure_ascii=False,
                indent=2,
            )

    # =====================================================
    # FULL LECTURE JSON
    # =====================================================

    print("\n3) Building lecture.json")

    lecture_json = {
        "document_name": Path(FILE_PATH).stem,
        "total_pages": len(
            lecture_pages
        ),
        "pages": lecture_pages,
    }

    lecture_output = (
        run_dir / "lecture.json"
    )

    with open(
        lecture_output,
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            lecture_json,
            f,
            ensure_ascii=False,
            indent=2,
        )

    # =====================================================
    # METADATA
    # =====================================================

    metadata = {
        "document": FILE_PATH,
        "total_pages": len(images),
    }

    with open(
        run_dir / "metadata.json",
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            metadata,
            f,
            ensure_ascii=False,
            indent=2,
        )

    print("\nDONE")

    # =====================================================
    # RAG GENERATION
    # =====================================================

    print("\n4) Generating rag.json")

    rag_generator = RagGenerator()

    rag_data = rag_generator.generate(
        lecture_json
    )

    rag_output = (
        knowledge_dir / "rag.json"
    )

    rag_generator.save(
        rag_data,
        rag_output,
    )

    # =====================================================
    # KNOWLEDGE NORMALIZATION
    # =====================================================

    print("\n5) Building normalized knowledge")

    chunker = KnowledgeChunker()

    normalized_knowledge = (
        chunker.chunk_lecture(
            lecture_json
        )
    )

    normalized_output = (
        knowledge_dir
        / "normalized_knowledge.json"
    )

    chunker.save(
        normalized_knowledge,
        normalized_output,
    )

    print(
        f"Generated "
        f"{normalized_knowledge['total_chunks']} "
        f"knowledge chunks"
    )

    # =====================================================
    # LECTURE CONTENT (raw text per page)
    # =====================================================

    print("\n6) Extracting lecture content")

    content_extractor = LectureContentExtractor()

    lecture_content = (
        content_extractor.extract(
            lecture_json
        )
    )

    content_output = (
        knowledge_dir
        / "lecture_content.json"
    )

    content_extractor.save(
        lecture_content,
        content_output,
    )

    print(
        f"Extracted content for "
        f"{lecture_content['total_pages']} "
        f"pages"
    )


if __name__ == "__main__":

    main()