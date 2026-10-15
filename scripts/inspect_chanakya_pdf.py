from pathlib import Path

from pypdf import PdfReader


PDF_PATH = Path("data-sources/final_geeta.pdf")


def main() -> None:
    reader = PdfReader(str(PDF_PATH))
    page = reader.pages[10]

    fonts = page["/Resources"]["/Font"]

    for name, font_ref in fonts.items():
        font = font_ref.get_object()

        base_font = str(font.get("/BaseFont", ""))

        if "Chanakya" not in base_font:
            continue

        print("=" * 80)
        print(f"FONT RESOURCE: {name}")
        print(f"BASE FONT: {base_font}")
        print(f"SUBTYPE: {font.get('/Subtype')}")
        print("=" * 80)

        descriptor_ref = font.get("/FontDescriptor")

        if not descriptor_ref:
            print("No FontDescriptor")
            continue

        descriptor = descriptor_ref.get_object()

        print("\nFONT DESCRIPTOR KEYS:")
        for key in descriptor.keys():
            print(f"  {key}: {descriptor[key]}")

        for key in ("/FontFile", "/FontFile2", "/FontFile3"):
            font_file_ref = descriptor.get(key)

            if not font_file_ref:
                continue

            font_file = font_file_ref.get_object()

            print(f"\n{key}:")
            print(f"  Object type: {type(font_file).__name__}")
            print(f"  Length: {font_file.get('/Length')}")
            print(f"  Filter: {font_file.get('/Filter')}")

            try:
                data = font_file.get_data()

                output = (
                    Path("data-sources")
                    / f"{name[1:]}_{key[1:].lower()}.bin"
                )

                output.write_bytes(data)

                print(f"  Extracted: {output}")
                print(f"  Bytes: {len(data):,}")

            except Exception as exc:
                print(f"  Could not extract: {exc}")


if __name__ == "__main__":
    main()