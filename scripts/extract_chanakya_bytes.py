from pathlib import Path
import re

from pypdf import PdfReader


PDF_PATH = Path("data-sources/final_geeta.pdf")


# PDF literal strings:
#   (hello)
#   (hello \(world\))
#
# PDF hex strings:
#   <9fe6e8d7cef7>
STRING_RE = re.compile(
    rb"""
    \(
        (?:
            \\[\s\S]       # escaped character
            | [^()\\]       # normal character
        )*
    \)
    |
    <
        [0-9A-Fa-f\s]+
    >
    """,
    re.VERBOSE,
)


def decode_pdf_literal_string(value: bytes) -> bytes:
    """
    Decode a PDF literal string while preserving the underlying
    byte values as much as possible.
    """

    assert value.startswith(b"(")
    assert value.endswith(b")")

    body = value[1:-1]

    result = bytearray()
    i = 0

    while i < len(body):
        byte = body[i]

        if byte != 0x5C:  # backslash
            result.append(byte)
            i += 1
            continue

        i += 1

        if i >= len(body):
            break

        escaped = body[i]

        mapping = {
            ord("n"): 0x0A,
            ord("r"): 0x0D,
            ord("t"): 0x09,
            ord("b"): 0x08,
            ord("f"): 0x0C,
            ord("("): 0x28,
            ord(")"): 0x29,
            ord("\\"): 0x5C,
        }

        if escaped in mapping:
            result.append(mapping[escaped])
            i += 1
            continue

        # Octal escape
        if ord("0") <= escaped <= ord("7"):
            digits = [escaped]
            i += 1

            while (
                i < len(body)
                and len(digits) < 3
                and ord("0") <= body[i] <= ord("7")
            ):
                digits.append(body[i])
                i += 1

            result.append(int(bytes(digits), 8))
            continue

        # Unknown escape: PDF treats it approximately as the escaped byte.
        result.append(escaped)
        i += 1

    return bytes(result)


def decode_pdf_string(token: bytes) -> bytes:
    token = token.strip()

    if token.startswith(b"("):
        return decode_pdf_literal_string(token)

    if token.startswith(b"<") and token.endswith(b">"):
        hex_data = re.sub(rb"\s+", b"", token[1:-1])

        if len(hex_data) % 2:
            hex_data += b"0"

        return bytes.fromhex(hex_data.decode("ascii"))

    raise ValueError(f"Unsupported PDF string: {token!r}")


def extract_strings(content: bytes):
    """
    Extract strings from a PDF content stream.

    This intentionally works on bytes rather than pypdf's decoded
    TextStringObject.
    """

    for match in STRING_RE.finditer(content):
        yield match.group(0)


def main():
    reader = PdfReader(str(PDF_PATH))

    # Page 11 = index 10
    page = reader.pages[10]

    raw = page.get_contents().get_data()

    print("=" * 80)
    print("RAW CONTENT STREAM")
    print("=" * 80)

    print(f"Bytes: {len(raw)}")

    # Print a small raw sample first.
    print("\nRAW SAMPLE:")
    print(raw[:2000])

    print("\n" + "=" * 80)
    print("PDF STRINGS")
    print("=" * 80)

    for index, token in enumerate(extract_strings(raw)):
        try:
            decoded = decode_pdf_string(token)
        except Exception as exc:
            print(f"\n[{index}] ERROR: {exc}")
            print(token)
            continue

        print(f"\n[{index}]")
        print(f"TOKEN : {token!r}")
        print(f"HEX   : {decoded.hex(' ')}")
        print(f"BYTES : {list(decoded)}")


if __name__ == "__main__":
    main()