"""Devanagari text normalisation shared by all sources (PRD §8).

Normal form for a verse:

- Unicode NFC.
- One line per half-verse (or per pāda line, if the source breaks lines that way).
- A single danda ``।`` where the source has one inside the verse, and one double
  danda ``॥`` at the end. No verse-number marker: the canonical reference carries it.
"""

import re
import unicodedata

DANDA = "\u0964"  # ।
DOUBLE_DANDA = "\u0965"  # ॥

# A trailing verse-number marker such as "।।1.1।।", "॥ २.४७ ॥", "।।18.78।" or "|| 3 ||".
_VERSE_MARKER = re.compile(
    r"[।॥|]+\s*[0-9०-९]+(?:\s*[.\-]\s*[0-9०-९]+)*\s*[।॥|]*\s*$"
)
_SPACES = re.compile(r"[ \t\u00a0]+")
# Devanagari block, plus spaces, newlines, ZWNJ and ZWJ.
_ALLOWED = re.compile(r"^[\u0900-\u097f \n\u200c\u200d]*$")


# Encoding errors common in Devanagari typed by Hindi typists or converted from legacy
# fonts. Each pattern is impossible in Sanskrit, so the repair is unambiguous:
_REPAIRS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    # i-sign moved in front of a conjunct: निश्िचतं → निश्चितं, तत्ित्रविधं → तत्त्रिविधं.
    # A vowel sign straight after a virama is never valid.
    (
        "i-sign before conjunct",
        re.compile("\u094d\u093f((?:[\u0915-\u0939]\u093c?\u094d)*[\u0915-\u0939]\u093c?)"),
        "\u094d\\1\u093f",
    ),
    # Extra र before vocalic ṛ: श्रृणु → शृणु (the cluster r + ṛ does not occur in Sanskrit).
    ("extra r before vocalic r", re.compile("\u094d\u0930\u0943"), "\u0943"),
    # Long vocalic ṝ typed as ṛ + nukta: पितृ़न् → पितॄन्.
    ("vocalic rr as r + nukta", re.compile("\u0943\u093c"), "\u0944"),
)


class TextValidationError(ValueError):
    pass


def repair_encoding(text: str) -> tuple[str, list[str]]:
    """Fix the known encoding errors above. Returns the text and the repairs made."""
    made: list[str] = []
    for name, pattern, replacement in _REPAIRS:
        text, count = pattern.subn(replacement, text)
        made.extend([name] * count)
    return text, made


def normalize_dandas(text: str) -> str:
    """ASCII bars and doubled single dandas become proper dandas."""
    text = text.replace("||", DOUBLE_DANDA).replace("|", DANDA)
    return text.replace(DANDA + DANDA, DOUBLE_DANDA)


def strip_verse_marker(text: str) -> str:
    return _VERSE_MARKER.sub("", text.rstrip()).rstrip()


def split_lines(text: str) -> list[str]:
    """Non-empty lines; a line holding two half-verses is split after its inner danda."""
    lines: list[str] = []
    for raw in text.splitlines():
        line = _SPACES.sub(" ", raw).strip()
        if not line:
            continue
        parts = re.split(rf"(?<={DANDA})(?!$)", line)
        lines.extend(part.strip() for part in parts if part.strip())
    return lines


def clean_verse_text(raw: str) -> str:
    """Normalise one verse's text (without its speaker line) to the normal form above."""
    text = unicodedata.normalize("NFC", raw)
    text = strip_verse_marker(text)
    text = normalize_dandas(text)
    lines = split_lines(text)
    if not lines:
        raise TextValidationError("verse text is empty")
    lines[-1] = lines[-1].rstrip(DANDA + DOUBLE_DANDA + " ") + DOUBLE_DANDA
    cleaned = "\n".join(lines)
    validate_devanagari(cleaned)
    return cleaned


def validate_devanagari(text: str) -> None:
    if not _ALLOWED.match(text):
        bad = sorted({ch for ch in text if not _ALLOWED.match(ch)})
        raise TextValidationError(f"unexpected characters {bad!r} in {text[:60]!r}")
    if re.search("\u094d[\u093e-\u094c]", text):
        raise TextValidationError(f"vowel sign after a virama: {text[:60]!r}")
    if DOUBLE_DANDA in text[:-1]:
        raise TextValidationError(f"double danda inside the verse: {text[:60]!r}")
