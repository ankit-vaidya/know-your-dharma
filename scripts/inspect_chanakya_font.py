from pathlib import Path

from fontTools.cffLib import CFFFontSet


FONT_FILES = [
    Path("data-sources/R17_fontfile3.bin"),
    Path("data-sources/R12_fontfile3.bin"),
]


def inspect_font(path: Path) -> None:
    print("\n" + "=" * 80)
    print(f"FONT: {path}")
    print("=" * 80)

    cff = CFFFontSet()

    # Keep the file open for the entire lifetime of the CFF object.
    file_handle = path.open("rb")

    try:
        cff.decompile(file_handle, otFont=None)

        print("CFF font names:")

        for index, font_name in enumerate(cff.keys()):
            font = cff[font_name]

            print(f"\nFont #{index}")
            print(f"Name: {font_name}")

            print("\nTop DICT keys:")
            for key in sorted(font.rawDict.keys()):
                print(f"  {key}")

            print("\nCharset:")
            charset = font.charset

            print(f"Total glyphs: {len(charset)}")

            for glyph_index, glyph_name in enumerate(charset):
                print(f"{glyph_index:4}: {glyph_name}")

            print("\nEncoding:")
            print(font.Encoding)

    finally:
        file_handle.close()


def main() -> None:
    for path in FONT_FILES:
        inspect_font(path)


if __name__ == "__main__":
    main()