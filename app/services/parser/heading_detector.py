import re
from dataclasses import dataclass

from app.services.parser.pdf_reader import TextBlock


HEADING_REGEX = re.compile(
    r"^(\d+(?:\.\d+)*)\s+(.+)$"
)


@dataclass
class Heading:

    number: str

    title: str

    level: int

    page: int

    font_size: float

    bbox: tuple


class HeadingDetector:

    def detect(self, blocks):

        headings = []

        for block in blocks:

            match = HEADING_REGEX.match(
                block.text
            )

            if match:

                number = match.group(1)

                title = match.group(2).strip()

                level = number.count(".") + 1

                headings.append(
                    Heading(
                        number=number,
                        title=title,
                        level=level,
                        page=block.page,
                        font_size=block.font_size,
                        bbox=block.bbox,
                    )
                )

            elif (
                block.is_bold
                and block.font_size >= 15
            ):

                headings.append(
                    Heading(
                        number="",
                        title=block.text.strip(),
                        level=1,
                        page=block.page,
                        font_size=block.font_size,
                        bbox=block.bbox,
                    )
                )

        return headings