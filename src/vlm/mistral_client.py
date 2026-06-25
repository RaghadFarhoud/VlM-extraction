import base64

from mistralai import Mistral


class VisionMistralClient:

    def __init__(self, api_key):

        self.client = Mistral(api_key=api_key)

        self.model = "pixtral-12b-2409"

    def encode_image(self, image_path):

        with open(image_path, "rb") as image_file:

            return base64.b64encode(
                image_file.read()
            ).decode("utf-8")

    def ask_image(
        self,
        image_path,
        prompt,
    ):

        base64_image = self.encode_image(image_path)

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt,
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{base64_image}"
                        },
                    },
                ],
            }
        ]

        response = self.client.chat.complete(
            model=self.model,
            messages=messages,
        )

        return response.choices[0].message.content