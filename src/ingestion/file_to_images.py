from pathlib import Path

import fitz


class FileToImagesConverter:

    def convert(
        self,
        pdf_path,
        output_dir,
    ):

        pdf_path = Path(pdf_path)

        output_dir = Path(output_dir)

        output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        doc = fitz.open(pdf_path)

        image_paths = []

        for page_index in range(len(doc)):

            page = doc.load_page(
                page_index
            )

            pix = page.get_pixmap(
                matrix=fitz.Matrix(2, 2)
            )

            output_path = (
                output_dir /
                f"page_{page_index + 1}.png"
            )

            pix.save(output_path)

            image_paths.append(
                str(output_path)
            )

        doc.close()

        return image_paths