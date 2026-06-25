import json
import uuid


class KnowledgeChunker:

    def chunk_lecture(
        self,
        lecture_data,
    ):

        chunks = []

        for page in lecture_data["pages"]:

            page_chunks = self._chunk_page(
                page
            )

            chunks.extend(
                page_chunks
            )

        return {
            "document_name": lecture_data[
                "document_name"
            ],

            "total_chunks": len(chunks),

            "chunks": chunks,
        }

    # =====================================================
    # PAGE CHUNKING
    # =====================================================

    def _chunk_page(
        self,
        page,
    ):

        chunks = []

        page_number = page["page"]

        # -------------------------------------------------
        # SUMMARY CHUNK
        # -------------------------------------------------

        if page.get("summary"):

            chunks.append({
                "chunk_id": self._id(),

                "chunk_type": "summary",

                "page": page_number,

                "title": page.get(
                    "title",
                    "",
                ),

                "content": page[
                    "summary"
                ],

                "keywords": page.get(
                    "keywords",
                    [],
                ),
                "raw_text": page.get("raw_text", ""),
                "embedding_text": (
                    page["summary"]
                ),
            })

        # -------------------------------------------------
        # DEFINITIONS
        # -------------------------------------------------

        for definition in page.get(
            "definitions",
            [],
        ):

            chunks.append({
                "chunk_id": self._id(),

                "chunk_type": "definition",

                "page": page_number,

                "concept": definition.get(
                    "term",
                    "",
                ),

                "content": definition.get(
                    "definition",
                    "",
                ),

                "embedding_text": (
                    f"{definition.get('term', '')}: "
                    f"{definition.get('definition', '')}"
                ),
            })

        # -------------------------------------------------
        # FORMULAS
        # -------------------------------------------------

        for formula in page.get(
            "formulas",
            [],
        ):

            chunks.append({
                "chunk_id": self._id(),

                "chunk_type": "formula",

                "page": page_number,

                "formula": formula,

                "embedding_text": formula,
            })

        # -------------------------------------------------
        # DIAGRAMS
        # -------------------------------------------------

        for diagram in page.get(
            "diagrams",
            [],
        ):

            chunks.append({
                "chunk_id": self._id(),

                "chunk_type": "diagram",

                "page": page_number,

                "diagram_type": diagram.get(
                    "type",
                    "",
                ),

                "content": diagram.get(
                    "description",
                    "",
                ),

                "embedding_text": (
                    diagram.get(
                        "description",
                        "",
                    )
                ),
            })

        # -------------------------------------------------
        # EXAM POINTS
        # -------------------------------------------------

        for point in page.get(
            "exam_points",
            [],
        ):

            chunks.append({
                "chunk_id": self._id(),

                "chunk_type": "exam_point",

                "page": page_number,

                "content": point,

                "embedding_text": point,
            })

        return chunks

    # =====================================================
    # ID GENERATOR
    # =====================================================

    def _id(self):

        return str(
            uuid.uuid4()
        )[:8]

    # =====================================================
    # SAVE
    # =====================================================

    def save(
        self,
        data,
        output_path,
    ):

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


