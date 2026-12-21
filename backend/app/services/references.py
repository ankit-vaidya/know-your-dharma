"""Canonical scripture references (PRD §9.1).

Format: ``<CODE>.<division>...<verse>``, for example ``BG.2.47``, ``VR.2.40.12``,
``UP.KATHA.1.2.18`` or ``MBH.1.9.5+1``.

- The code is an upper-case registered scripture code.
- A division is a number or an upper-case name (``KATHA``).
- A verse label is a number, or ``<n>+<k>`` for the k-th unnumbered verse printed
  after verse n (e.g. southern-recension verses in the Gita Press Mahabharata).

Numbers never have leading zeros, so each verse has exactly one spelling.
Every reference stored in the database must be built with these helpers.
"""

import re
from dataclasses import dataclass

_CODE = r"[A-Z][A-Z0-9]{0,15}"
_NUMBER = r"(?:0|[1-9][0-9]*)"
_NAME = r"[A-Z][A-Z0-9]*"
_DIVISION = rf"(?:{_NUMBER}|{_NAME})"
_VERSE_LABEL = rf"{_NUMBER}(?:\+[1-9][0-9]*)?"

_CODE_RE = re.compile(rf"^{_CODE}$")
_DIVISION_RE = re.compile(rf"^{_DIVISION}$")
_VERSE_LABEL_RE = re.compile(rf"^{_VERSE_LABEL}$")


class InvalidReferenceError(ValueError):
    pass


@dataclass(frozen=True)
class VerseLabel:
    number: int
    extra: int | None = None

    def __str__(self) -> str:
        return f"{self.number}" if self.extra is None else f"{self.number}+{self.extra}"


def format_verse_label(number: int, extra: int | None = None) -> str:
    """``format_verse_label(5)`` → ``"5"``; ``format_verse_label(5, 1)`` → ``"5+1"``."""
    if number < 0:
        raise InvalidReferenceError(f"verse number must not be negative: {number}")
    if extra is not None and extra < 1:
        raise InvalidReferenceError(f"extra verse index must be 1 or more: {extra}")
    return str(VerseLabel(number, extra))


def parse_verse_label(label: str) -> VerseLabel:
    if not _VERSE_LABEL_RE.match(label):
        raise InvalidReferenceError(f"invalid verse label: {label!r}")
    number, _, extra = label.partition("+")
    return VerseLabel(int(number), int(extra) if extra else None)


def make_reference(code: str, *divisions: int | str, verse: str | None = None) -> str:
    """Build a section reference (no ``verse``) or a verse reference.

    ``make_reference("BG", 2)`` → ``"BG.2"``;
    ``make_reference("BG", 2, verse="47")`` → ``"BG.2.47"``.
    """
    if not _CODE_RE.match(code):
        raise InvalidReferenceError(f"invalid scripture code: {code!r}")

    parts = [code]
    for division in divisions:
        text = str(division)
        if not _DIVISION_RE.match(text):
            raise InvalidReferenceError(f"invalid division: {division!r}")
        parts.append(text)

    if verse is not None:
        parse_verse_label(verse)
        parts.append(verse)

    if len(parts) == 1:
        raise InvalidReferenceError("a reference needs at least one division or a verse")
    return ".".join(parts)


@dataclass(frozen=True)
class Reference:
    code: str
    parts: tuple[str, ...]

    @property
    def last(self) -> str:
        return self.parts[-1]

    def __str__(self) -> str:
        return ".".join((self.code, *self.parts))


def parse_reference(reference: str) -> Reference:
    """Split and validate a reference. Only the last part may carry a ``+k`` suffix.

    Whether the last part is a verse or a division depends on what the reference
    points to, which the caller knows.
    """
    code, *parts = reference.split(".")
    if not _CODE_RE.match(code) or not parts:
        raise InvalidReferenceError(f"invalid reference: {reference!r}")
    for part in parts[:-1]:
        if not _DIVISION_RE.match(part):
            raise InvalidReferenceError(f"invalid reference: {reference!r}")
    if not (_DIVISION_RE.match(parts[-1]) or _VERSE_LABEL_RE.match(parts[-1])):
        raise InvalidReferenceError(f"invalid reference: {reference!r}")
    return Reference(code, tuple(parts))


def is_valid_reference(reference: str) -> bool:
    try:
        parse_reference(reference)
    except InvalidReferenceError:
        return False
    return True
