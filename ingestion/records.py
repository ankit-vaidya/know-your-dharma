"""Source-independent records produced by a parser and consumed by the loader.

A parser turns a source into a :class:`Dataset`. The dataset is written to a JSONL
file (one record per line, with a ``kind`` field) so it can be reviewed and diffed
before anything touches the database.
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

FORMAT_VERSION = 1


@dataclass(frozen=True)
class ScriptureRecord:
    code: str
    slug: str
    name: str
    tradition: str | None
    numbering_system: str


@dataclass(frozen=True)
class SourceRecord:
    name: str
    source_type: str
    url: str
    license: str
    description: str


@dataclass(frozen=True)
class RightsRecord:
    rights_status: str
    display_policy: str
    licence: str
    attribution_text: str
    page_image_allowed: bool = False
    evidence_uri: str | None = None
    decided_at: str | None = None  # ISO date of the human decision


@dataclass(frozen=True)
class EditionRecord:
    title: str
    language: str
    edition_identifier: str
    description: str
    rights: RightsRecord


@dataclass(frozen=True)
class SectionRecord:
    reference: str
    section_type: str
    number: int | None
    name: str
    sort_order: int
    parent_reference: str | None = None


@dataclass(frozen=True)
class ContentRecord:
    content_type: str
    language: str
    text: str


@dataclass(frozen=True)
class VerseRecord:
    reference: str
    section_reference: str
    verse_number: int
    verse_label: str
    recension: str | None
    speaker: str | None
    sort_order: int
    # The verse's reference in the edition's own numbering (PRD §9.2).
    source_reference: str
    contents: tuple[ContentRecord, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class Dataset:
    scripture: ScriptureRecord
    source: SourceRecord
    edition: EditionRecord
    sections: tuple[SectionRecord, ...]
    verses: tuple[VerseRecord, ...]
    # Provenance of the parse itself: parser name/version, input file checksums.
    provenance: dict[str, Any] = field(default_factory=dict)


def write_jsonl(dataset: Dataset, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = [
        {"kind": "header", "format_version": FORMAT_VERSION, **dataset.provenance},
        {"kind": "scripture", **asdict(dataset.scripture)},
        {"kind": "source", **asdict(dataset.source)},
        {"kind": "edition", **asdict(dataset.edition)},
        *({"kind": "section", **asdict(s)} for s in dataset.sections),
        *({"kind": "verse", **asdict(v)} for v in dataset.verses),
    ]
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> Dataset:
    by_kind: dict[str, list[dict[str, Any]]] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                by_kind.setdefault(row.pop("kind"), []).append(row)

    (header,) = by_kind["header"]
    if header.pop("format_version") != FORMAT_VERSION:
        raise ValueError(f"{path}: unsupported format version")
    (scripture,) = by_kind["scripture"]
    (source,) = by_kind["source"]
    (edition,) = by_kind["edition"]
    edition["rights"] = RightsRecord(**edition["rights"])

    verses = []
    for row in by_kind.get("verse", []):
        row["contents"] = tuple(ContentRecord(**c) for c in row["contents"])
        verses.append(VerseRecord(**row))

    return Dataset(
        scripture=ScriptureRecord(**scripture),
        source=SourceRecord(**source),
        edition=EditionRecord(**edition),
        sections=tuple(SectionRecord(**s) for s in by_kind.get("section", [])),
        verses=tuple(verses),
        provenance=header,
    )
