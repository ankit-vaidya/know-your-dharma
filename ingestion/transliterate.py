"""IAST → Devanagari transliteration.

Covers the IAST used by GRETIL Sanskrit texts: vowels including ṝ ḷ ḹ, all
consonants, anusvāra ṃ, visarga ḥ, candrabindu m̐ and avagraha '. Characters that
are not letters (spaces, punctuation) pass through unchanged. Input is expected to
be lower case.
"""

import unicodedata

VIRAMA = "\u094d"

_VOWELS = {
    # IAST: (independent form, vowel sign after a consonant)
    "a": ("अ", ""),
    "ā": ("आ", "ा"),
    "i": ("इ", "ि"),
    "ī": ("ई", "ी"),
    "u": ("उ", "ु"),
    "ū": ("ऊ", "ू"),
    "ṛ": ("ऋ", "ृ"),
    "ṝ": ("ॠ", "ॄ"),
    "ḷ": ("ऌ", "ॢ"),
    "ḹ": ("ॡ", "ॣ"),
    "e": ("ए", "े"),
    "ai": ("ऐ", "ै"),
    "o": ("ओ", "ो"),
    "au": ("औ", "ौ"),
}

_CONSONANTS = {
    "kh": "ख", "gh": "घ", "ch": "छ", "jh": "झ", "ṭh": "ठ", "ḍh": "ढ",
    "th": "थ", "dh": "ध", "ph": "फ", "bh": "भ",
    "k": "क", "g": "ग", "ṅ": "ङ", "c": "च", "j": "ज", "ñ": "ञ",
    "ṭ": "ट", "ḍ": "ड", "ṇ": "ण", "t": "त", "d": "द", "n": "न",
    "p": "प", "b": "ब", "m": "म", "y": "य", "r": "र", "l": "ल", "ḻ": "ळ",
    "v": "व", "ś": "श", "ṣ": "ष", "s": "स", "h": "ह",
}

_MARKS = {"ṃ": "ं", "ḥ": "ः", "m̐": "ँ", "'": "ऽ"}

_LETTERS = set("".join([*_VOWELS, *_CONSONANTS, *_MARKS]))


class TransliterationError(ValueError):
    pass


def _match(text: str, i: int, table: dict) -> str | None:
    for size in (2, 1):
        token = text[i : i + size]
        if len(token) == size and token in table:
            return token
    return None


def iast_to_devanagari(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    out: list[str] = []
    i = 0
    pending_consonant = False  # last output was a consonant still waiting for a vowel
    while i < len(text):
        if mark := _match(text, i, _MARKS):
            if pending_consonant:
                out.append(VIRAMA)
                pending_consonant = False
            out.append(_MARKS[mark])
            i += len(mark)
            continue
        if consonant := _match(text, i, _CONSONANTS):
            if pending_consonant:
                out.append(VIRAMA)
            out.append(_CONSONANTS[consonant])
            pending_consonant = True
            i += len(consonant)
            continue
        if vowel := _match(text, i, _VOWELS):
            independent, sign = _VOWELS[vowel]
            out.append(sign if pending_consonant else independent)
            pending_consonant = False
            i += len(vowel)
            continue
        char = text[i]
        if char.isalpha() or char in _LETTERS:
            raise TransliterationError(f"cannot transliterate {char!r} in {text!r}")
        if pending_consonant:
            out.append(VIRAMA)
            pending_consonant = False
        out.append(char)
        i += 1
    if pending_consonant:
        out.append(VIRAMA)
    return "".join(out)
