
from src.vlm.mistral_client import VisionMistralClient


API_KEY = "RZlDwI858cUwDn81lTNqoPPilM0SBYxI"


client = VisionMistralClient(API_KEY)


response = client.ask_image(
    image_path="output_test/pages/page_3.png",
    prompt="""
Describe this educational slide in detail.
""",
)

print(response)