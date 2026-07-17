from app.services.parser.pdf_reader import PDFReader
from app.services.parser.heading_detector import HeadingDetector

reader = PDFReader("data/ct200_manual.pdf")

blocks = reader.extract_blocks()

print("=" * 80)
print("TOTAL BLOCKS")
print(len(blocks))
print("=" * 80)

detector = HeadingDetector()

headings = detector.detect(blocks)

print()

print("=" * 80)
print("HEADINGS")
print("=" * 80)

for heading in headings:
    print(
        heading.level,
        heading.number,
        heading.title,
    )