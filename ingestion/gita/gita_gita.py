"""Parser for the Bhagavad Gita Sanskrit text in github.com/gita/gita.

Only ``verse.json → text`` and ``chapters.json → chapter_number, name, verses_count``
are used. The dataset's translations, transliterations, word meanings and chapter
summaries are modern copyrighted works and are ignored (PRD §48.1).

Quirks handled:

- 701 verses: chapter 13 starts with the extra verse ("प्रकृतिं पुरुषं चैव…") printed
  in some editions. It becomes ``BG.13.0+1`` with recension ``additional``, and the
  dataset's 13.n becomes canonical ``BG.13.(n-1)``.
- Speaker lines ("अर्जुन उवाच", "श्री भगवानुवाच") open a verse, sometimes glued to the
  text with no line break. They are split off into a ``speaker_line`` content row,
  and every verse gets the speaker of the nearest preceding speaker line.
- 1.28: standard editions print "अर्जुन उवाच" between the verse's two halves (the first
  half is still Sanjaya narrating). The dataset puts it at the top. The verse is
  attributed to Sanjaya and Arjuna speaks from 1.29, which gives the traditional
  totals: Krishna 574, Arjuna 84, Sanjaya 41, Dhritarashtra 1.
- "।।" for "॥", Arabic-numeral markers ("।।1.1।।"), and two half-verses on one line.
- Encoding errors (``ingestion.text.repair_encoding``): the i-sign moved in front of a
  conjunct (निश्िचतं), श्रृ for शृ, and ृ + nukta for ॄ. Every repair is listed in the
  output header under ``encoding_repairs``.
"""

import hashlib
import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from backend.app.models.verse import RECENSION_ADDITIONAL
from backend.app.models.verse_content import (
    CONTENT_TYPE_MULA,
    CONTENT_TYPE_SPEAKER_LINE,
)
from backend.app.services.references import format_verse_label, make_reference
from ingestion.records import (
    ContentRecord,
    Dataset,
    EditionRecord,
    RightsRecord,
    ScriptureRecord,
    SectionRecord,
    SourceRecord,
    VerseRecord,
)
from ingestion.text import clean_verse_text, repair_encoding

PARSER = "ingestion.gita.gita_gita"
PARSER_VERSION = "2"

CODE = "BG"
LANGUAGE = "sa"

# Verses per chapter in the canonical 700-verse numbering.
CANONICAL_VERSE_COUNTS = (47, 72, 43, 42, 29, 47, 30, 28, 34, 42, 55, 20, 34, 27, 20, 24, 28, 78)
EXTRA_VERSE_CHAPTER = 13
EXTRA_VERSE_OPENING = "प्रकृतिं पुरुषं"

# The files this parser was written against (see docs/DEVELOPMENT.md, "Known source files").
UPSTREAM_COMMITS = {"verse.json": "700c0159", "chapters.json": "5e6c3774"}
EXPECTED_SHA256 = {
    "verse.json": "bb599e666e552bd6",
    "chapters.json": "d435d980cef34fcb",
}

# Name in the speaker line → stable speaker key.
SPEAKERS = {
    "धृतराष्ट्र": "dhritarashtra",
    "सञ्जय": "sanjaya",
    "संजय": "sanjaya",
    "अर्जुन": "arjuna",
    "श्रीभगवान्": "krishna",
}

# Verses whose speaker line belongs between their halves, so the change of speaker
# takes effect from the next verse (dataset numbering).
SPEAKER_CHANGES_AFTER_VERSE = {(1, 28)}

# "श्री भगवानुवाच" (sandhi of भगवान् + उवाच) or "<name> उवाच", at the very start.
_SPEAKER_LINE = re.compile(r"^\s*(?:(?P<bhagavan>श्री\s*भगवानुवाच)|(?P<name>[^\s।॥]+)\s+उवाच)")


class GitaSourceError(ValueError):
    pass


@dataclass(frozen=True)
class SpeakerLine:
    text: str  # as printed, whitespace-normalised
    speaker: str


def split_speaker_line(text: str) -> tuple[SpeakerLine | None, str]:
    """Split a leading speaker line off a verse's raw text."""
    match = _SPEAKER_LINE.match(text)
    if not match:
        return None, text
    if match.group("bhagavan"):
        name = "श्रीभगवान्"
    else:
        name = match.group("name")
    if name not in SPEAKERS:
        raise GitaSourceError(f"unknown speaker {name!r} in {text[:40]!r}")
    printed = " ".join(match.group(0).split())
    return SpeakerLine(printed, SPEAKERS[name]), text[match.end() :]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise GitaSourceError(f"missing source file: {path}")
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def parse(source_dir: Path) -> Dataset:
    """Parse ``verse.json`` and ``chapters.json`` from ``source_dir``."""
    verse_path = source_dir / "verse.json"
    chapters_path = source_dir / "chapters.json"
    dataset = build_dataset(_load_json(verse_path), _load_json(chapters_path))

    checksums = {"verse.json": _sha256(verse_path), "chapters.json": _sha256(chapters_path)}
    warnings = [
        f"{name} differs from the file this parser was checked against "
        f"(sha256 {EXPECTED_SHA256[name]}…); review the output before loading"
        for name, digest in checksums.items()
        if not digest.startswith(EXPECTED_SHA256[name])
    ]
    provenance = {
        **dataset.provenance,
        "parser": PARSER,
        "parser_version": PARSER_VERSION,
        "inputs": {name: {"sha256": digest} for name, digest in checksums.items()},
        "warnings": warnings,
    }
    return replace(dataset, provenance=provenance)


def build_dataset(
    verses: Iterable[Mapping[str, Any]],
    chapters: Iterable[Mapping[str, Any]],
) -> Dataset:
    chapter_names = {int(c["chapter_number"]): str(c["name"]).strip() for c in chapters}
    if sorted(chapter_names) != list(range(1, 19)):
        raise GitaSourceError(f"expected chapters 1-18, got {sorted(chapter_names)}")

    by_chapter: dict[int, list[Mapping[str, Any]]] = {}
    for row in verses:
        by_chapter.setdefault(int(row["chapter_number"]), []).append(row)
    if sorted(by_chapter) != list(range(1, 19)):
        raise GitaSourceError(f"expected verses for chapters 1-18, got {sorted(by_chapter)}")

    sections = tuple(
        SectionRecord(
            reference=make_reference(CODE, chapter),
            section_type="chapter",
            number=chapter,
            name=chapter_names[chapter],
            sort_order=chapter,
        )
        for chapter in range(1, 19)
    )

    records: list[VerseRecord] = []
    repairs: dict[str, list[str]] = {}
    speaker: str | None = None
    for chapter in range(1, 19):
        rows = sorted(by_chapter[chapter], key=lambda r: int(r["verse_number"]))
        numbers = [int(r["verse_number"]) for r in rows]
        if numbers != list(range(1, len(rows) + 1)):
            raise GitaSourceError(f"chapter {chapter}: verse numbers are not 1..{len(rows)}")

        has_extra = _has_extra_verse(chapter, rows)
        for index, row in enumerate(rows, start=1):
            source_number = int(row["verse_number"])
            line, body = split_speaker_line(str(row["text"]))
            next_speaker = None
            if line and (chapter, source_number) in SPEAKER_CHANGES_AFTER_VERSE:
                next_speaker = line.speaker
            elif line:
                speaker = line.speaker
            if speaker is None:
                raise GitaSourceError(f"{chapter}.{source_number}: no speaker line before it")

            if has_extra and source_number == 1:
                number, label, recension = 0, format_verse_label(0, 1), RECENSION_ADDITIONAL
            else:
                number = source_number - 1 if has_extra else source_number
                label, recension = format_verse_label(number), None

            reference = make_reference(CODE, chapter, verse=label)
            body, made = repair_encoding(body)
            if made:
                repairs[reference] = made
            contents = [ContentRecord(CONTENT_TYPE_MULA, LANGUAGE, clean_verse_text(body))]
            if line:
                contents.append(ContentRecord(CONTENT_TYPE_SPEAKER_LINE, LANGUAGE, line.text))

            records.append(
                VerseRecord(
                    reference=reference,
                    section_reference=make_reference(CODE, chapter),
                    verse_number=number,
                    verse_label=label,
                    recension=recension,
                    speaker=speaker,
                    sort_order=index,
                    source_reference=f"{chapter}.{source_number}",
                    contents=tuple(contents),
                )
            )
            if next_speaker:
                speaker = next_speaker

    main_text = [r for r in records if r.recension is None]
    if len(main_text) != sum(CANONICAL_VERSE_COUNTS):
        raise GitaSourceError(f"expected 700 canonical verses, got {len(main_text)}")

    return Dataset(
        scripture=SCRIPTURE,
        source=SOURCE,
        edition=EDITION,
        sections=sections,
        verses=tuple(records),
        provenance={"encoding_repairs": repairs},
    )


def _has_extra_verse(chapter: int, rows: list[Mapping[str, Any]]) -> bool:
    expected = CANONICAL_VERSE_COUNTS[chapter - 1]
    if len(rows) == expected:
        return False
    if chapter == EXTRA_VERSE_CHAPTER and len(rows) == expected + 1:
        _, body = split_speaker_line(str(rows[0]["text"]))
        if body.strip().startswith(EXTRA_VERSE_OPENING):
            return True
    raise GitaSourceError(
        f"chapter {chapter}: {len(rows)} verses, expected {expected} "
        "(or one extra verse before 13.1)"
    )


SCRIPTURE = ScriptureRecord(
    code=CODE,
    slug="gita",
    name="Bhagavad Gita",
    tradition="Sanatan Dharma",
    numbering_system=(
        "Standard 700-verse numbering, 18 chapters. The extra verse some editions print "
        "before 13.1 (प्रकृतिं पुरुषं चैव…) is BG.13.0+1 with recension 'additional'."
    ),
)

SOURCE = SourceRecord(
    name="gita/gita",
    source_type="dataset",
    url="https://github.com/gita/gita",
    license="Unlicense",
    description=(
        f"data/verse.json (commit {UPSTREAM_COMMITS['verse.json']}) and data/chapters.json "
        f"(commit {UPSTREAM_COMMITS['chapters.json']}). Only the Sanskrit verse text and "
        "chapter names are used. The printed edition behind the Sanskrit is not stated."
    ),
)

EDITION = EditionRecord(
    title="Bhagavad Gita, Sanskrit text (gita/gita dataset)",
    language=LANGUAGE,
    edition_identifier=f"gita/gita@{UPSTREAM_COMMITS['verse.json']}",
    description="Native numbering has 701 verses: its 13.1 is the extra verse BG.13.0+1.",
    rights=RightsRecord(
        rights_status="public_domain",
        display_policy="full_text",
        licence="Sanskrit mūla: public domain. Dataset: Unlicense.",
        attribution_text="Sanskrit text: gita/gita (github.com/gita/gita), Unlicense.",
        decided_at="2026-12-23",
    ),
)
