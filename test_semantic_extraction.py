import json

from src.vlm.educational_page_extractor import (
    EducationalPageExtractor,
)


API_KEY = "RZlDwI858cUwDn81lTNqoPPilM0SBYxI"


extractor = EducationalPageExtractor(
    API_KEY
)


result = extractor.extract_page(
    image_path="output_test/pages/page_3.png",
    page_number=3,
)


print(
    json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    )
)