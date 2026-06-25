import json


class RagGenerator:

    def generate(
        self,
        lecture_data,
    ):

        rag_output = {
            "document_id": lecture_data[
                "document_name"
            ],
            "total_pages": lecture_data[
                "total_pages"
            ],
            "chunks": [],
        }

        for page in lecture_data["pages"]:

            chunk = {
                "chunk_id": (
                    f"{lecture_data['document_name']}"
                    f"_p{page['page']}"
                ),

                "page": page["page"],

                "title": page.get(
                    "title",
                    "",
                ),

                "topic": page.get(
                    "topic",
                    "",
                ),

                "page_type": page.get(
                    "page_type",
                    "",
                ),

                "summary": page.get(
                    "summary",
                    "",
                ),

                "keywords": page.get(
                    "keywords",
                    [],
                ),

                "definitions": page.get(
                    "definitions",
                    [],
                ),

                "formulas": page.get(
                    "formulas",
                    [],
                ),

                "visual_description": (
                    self._build_visual_description(
                        page
                    )
                ),

                "embedding_text": page.get(
                    "embedding_text",
                    "",
                ),

                "image": page.get(
                    "image",
                    "",
                ),
            }

            rag_output["chunks"].append(
                chunk
            )

        return rag_output

    def _build_visual_description(
        self,
        page,
    ):

        diagrams = page.get(
            "diagrams",
            [],
        )

        if not diagrams:
            return ""

        descriptions = []

        for d in diagrams:

            descriptions.append(
                d.get(
                    "description",
                    "",
                )
            )

        return " | ".join(
            descriptions
        )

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