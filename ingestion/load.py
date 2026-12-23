"""Load a parsed :class:`~ingestion.records.Dataset` into PostgreSQL.

Idempotent: every row is matched on its natural key (scripture code, section and
verse reference, verse content variant). A re-run inserts what is missing and leaves
existing rows alone. When an existing row's values differ from the incoming record,
the stored values are **kept** and the difference is reported as a flag for review
(stored text may already have been corrected by hand).

Rights records are only ever created, never overwritten: changing a rights decision
is a human action (PRD §48).
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import (
    Edition,
    EditionRights,
    Scripture,
    Section,
    Source,
    Verse,
    VerseContent,
)
from ingestion.records import Dataset


@dataclass(frozen=True)
class Flag:
    """An existing row whose stored values differ from the incoming record."""

    entity: str
    key: str
    differences: dict[str, dict[str, Any]]  # field → {"stored": …, "incoming": …}


@dataclass
class LoadReport:
    created: dict[str, int] = field(default_factory=dict)
    unchanged: dict[str, int] = field(default_factory=dict)
    flags: list[Flag] = field(default_factory=list)

    def count(self, bucket: dict[str, int], entity: str) -> None:
        bucket[entity] = bucket.get(entity, 0) + 1


def compare(stored: Mapping[str, Any], incoming: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Fields whose stored value differs from the incoming one."""
    return {
        name: {"stored": stored.get(name), "incoming": value}
        for name, value in incoming.items()
        if stored.get(name) != value
    }


def _reconcile(
    report: LoadReport,
    entity: str,
    key: str,
    row: Any | None,
    values: Mapping[str, Any],
) -> bool:
    """Record what happens to one row. Returns True when the row must be created."""
    if row is None:
        report.count(report.created, entity)
        return True
    differences = compare({name: getattr(row, name) for name in values}, values)
    if differences:
        report.flags.append(Flag(entity, key, differences))
    else:
        report.count(report.unchanged, entity)
    return False


def load_dataset(session: Session, dataset: Dataset) -> LoadReport:
    """Apply ``dataset`` in the session's transaction. The caller commits or rolls back."""
    report = LoadReport()
    s = dataset.scripture

    values = {"name": s.name, "slug": s.slug, "tradition": s.tradition,
              "numbering_system": s.numbering_system}
    scripture = session.scalar(select(Scripture).where(Scripture.code == s.code))
    if _reconcile(report, "scripture", s.code, scripture, values):
        scripture = Scripture(code=s.code, **values)
        session.add(scripture)
        session.flush()

    src = dataset.source
    values = {"name": src.name, "source_type": src.source_type, "license": src.license,
              "description": src.description}
    source = session.scalar(select(Source).where(Source.url == src.url))
    if _reconcile(report, "source", src.url, source, values):
        source = Source(url=src.url, **values)
        session.add(source)
        session.flush()

    ed = dataset.edition
    values = {"title": ed.title, "language": ed.language, "description": ed.description,
              "source_id": source.id}
    edition = session.scalar(
        select(Edition).where(
            Edition.scripture_id == scripture.id,
            Edition.edition_identifier == ed.edition_identifier,
        )
    )
    if _reconcile(report, "edition", ed.edition_identifier, edition, values):
        edition = Edition(scripture_id=scripture.id, edition_identifier=ed.edition_identifier,
                          **values)
        session.add(edition)
        session.flush()

    if session.get(EditionRights, edition.id) is None:
        r = ed.rights
        session.add(
            EditionRights(
                edition_id=edition.id,
                rights_status=r.rights_status,
                display_policy=r.display_policy,
                licence=r.licence,
                attribution_text=r.attribution_text,
                page_image_allowed=r.page_image_allowed,
                evidence_uri=r.evidence_uri,
                decided_at=_decided_at(r.decided_at),
            )
        )
        report.count(report.created, "edition_rights")
    else:
        report.count(report.unchanged, "edition_rights")

    sections = {
        row.reference: row
        for row in session.scalars(select(Section).where(Section.scripture_id == scripture.id))
    }
    for rec in dataset.sections:
        parent = sections[rec.parent_reference] if rec.parent_reference else None
        values = {"section_type": rec.section_type, "number": rec.number, "name": rec.name,
                  "sort_order": rec.sort_order, "parent_id": parent.id if parent else None}
        if _reconcile(report, "section", rec.reference, sections.get(rec.reference), values):
            row = Section(scripture_id=scripture.id, reference=rec.reference, **values)
            session.add(row)
            session.flush()
            sections[rec.reference] = row

    section_ids = [row.id for row in sections.values()]
    verses = {
        row.reference: row
        for row in session.scalars(select(Verse).where(Verse.section_id.in_(section_ids)))
    }
    contents = {
        (c.verse_id, c.content_type, c.language): c
        for c in session.scalars(
            select(VerseContent).where(VerseContent.edition_id == edition.id)
        )
    }
    for rec in dataset.verses:
        values = {"section_id": sections[rec.section_reference].id,
                  "verse_number": rec.verse_number, "verse_label": rec.verse_label,
                  "recension": rec.recension, "speaker": rec.speaker,
                  "sort_order": rec.sort_order}
        verse = verses.get(rec.reference)
        if _reconcile(report, "verse", rec.reference, verse, values):
            verse = Verse(reference=rec.reference, **values)
            session.add(verse)
            session.flush()
            verses[rec.reference] = verse

        for content in rec.contents:
            key = (verse.id, content.content_type, content.language)
            values = {"text": content.text, "source_reference": rec.source_reference}
            label = f"{rec.reference} {content.content_type}/{content.language}"
            if _reconcile(report, "verse_content", label, contents.get(key), values):
                session.add(
                    VerseContent(verse_id=verse.id, edition_id=edition.id,
                                 content_type=content.content_type,
                                 language=content.language, **values)
                )

    session.flush()
    return report


def _decided_at(value: str | None) -> datetime | None:
    if value is None:
        return None
    return datetime.combine(date.fromisoformat(value), datetime.min.time(), tzinfo=UTC)
