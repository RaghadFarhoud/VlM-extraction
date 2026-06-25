import json
import re

from src.vlm.mistral_client import (
    VisionMistralClient,
)

from src.vlm.prompts import (
    EDUCATIONAL_PAGE_PROMPT,
)


class EducationalPageExtractor:

    def __init__(self, api_key):

        self.client = VisionMistralClient(
            api_key
        )

    def _clean_json_response(self, text):

        text = text.strip()

        # إزالة markdown json fences
        text = re.sub(
            r"^```json",
            "",
            text,
        )

        text = re.sub(
            r"```$",
            "",
            text,
        )

        return text.strip()

    def extract_page(
        self,
        image_path,
        page_number,
    ):

        response = self.client.ask_image(
            image_path=image_path,
            prompt=EDUCATIONAL_PAGE_PROMPT,
        )

        cleaned_response = self._clean_json_response(
            response
        )

        try:

            data = json.loads(
                cleaned_response
            )

        except Exception:

            data = {
                "parse_error": True,
                "raw_response": response,
            }

        data["page"] = page_number
        data["image"] = image_path

        return data