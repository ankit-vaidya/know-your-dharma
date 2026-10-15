from pathlib import Path

from pypdf import PdfReader
from lipi import HindiPreprocessor


PDF_PATH = Path("data-sources/final_geeta.pdf")


def main() -> None:
    reader = PdfReader(str(PDF_PATH))

    print(f"Pages: {len(reader.pages)}")

    # Page 11 contains the beginning of Chapter 1 in our PDF.
    page = reader.pages[10]

    raw_text = page.extract_text() or ""

    print("\n" + "=" * 80)
    print("RAW EXTRACTED TEXT")
    print("=" * 80)
    print(raw_text[:3000])

    converted = HindiPreprocessor.convert(
        raw_text,
        font_type="chanakya",
    )

    print("\n" + "=" * 80)
    print("CHANAKYA → UNICODE")
    print("=" * 80)
    print(converted[:3000])


if __name__ == "__main__":
    main()