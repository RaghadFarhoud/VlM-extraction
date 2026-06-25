import json


class LectureContentExtractor:

    def extract(
        self,
        lecture_data,
    ):

        pages = []

        for page in lecture_data["pages"]:

            pages.append({
                "page": page["page"],
                "title": page.get(
                    "title",
                    "",
                ),
                "topic": page.get(
                    "topic",
                    "",
                ),
                "raw_text": page.get(
                    "raw_text",
                    "",
                ),
            })

        return {
            "document_name": lecture_data[
                "document_name"
            ],
            "total_pages": lecture_data[
                "total_pages"
            ],
            "pages": pages,
        }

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