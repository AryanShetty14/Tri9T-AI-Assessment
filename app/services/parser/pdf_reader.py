from dataclasses import dataclass
from pathlib import Path
from typing import List

import fitz


@dataclass
class TextBlock:
    page: int
    text: str
    bbox: tuple
    font_size: float
    font_name: str
    is_bold: bool


class PDFReader:
    """
    Reads a PDF and extracts text blocks while preserving
    layout information.
    """

    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)

    def extract_blocks(self) -> List[TextBlock]:

        document = fitz.open(self.pdf_path)

        blocks: List[TextBlock] = []

        for page_number, page in enumerate(document):

            page_dict = page.get_text("dict")

            for block in page_dict["blocks"]:

                if "lines" not in block:
                    continue

                text = ""
                font_size = 0
                font_name = ""
                bold = False

                for line in block["lines"]:

                    for span in line["spans"]:

                        text += span["text"]

                        if span["size"] > font_size:
                            font_size = span["size"]

                        font_name = span["font"]

                        if "Bold" in span["font"]:

                            bold = True

                    text += "\n"

                text = text.strip()

                if not text:
                    continue

                blocks.append(
                    TextBlock(
                        page=page_number + 1,
                        text=text,
                        bbox=block["bbox"],
                        font_size=font_size,
                        font_name=font_name,
                        is_bold=bold,
                    )
                )

        document.close()

        return blocks