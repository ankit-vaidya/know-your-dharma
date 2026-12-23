import uuid
from datetime import datetime

from backend.app.db.base import Base
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Recension values for verses that are not part of the main text of the canonical
# numbering system (PRD §9.2). NULL means the main text.
RECENSION_DAKSHINATYA = "dakshinatya"
# A verse printed only in some editions, e.g. the verse before BG 13.1.
RECENSION_ADDITIONAL = "additional"


class Verse(Base):
    __tablename__ = "verses"

    __table_args__ = (
        UniqueConstraint(
            "section_id",
            "verse_label",
            name="uq_verses_section_label",
        ),
        # "5" for a numbered verse; "5+1", "5+2" … for unnumbered verses printed
        # after verse 5 (e.g. southern-recension verses). See PRD §9.1.
        CheckConstraint(
            r"verse_label ~ '^(0|[1-9][0-9]*)(\+[1-9][0-9]*)?$'",
            name="ck_verses_verse_label_format",
        ),
        CheckConstraint(
            "split_part(verse_label, '+', 1)::integer = verse_number",
            name="ck_verses_label_matches_number",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    section_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("sections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # The numbered verse this verse is, or follows. Used for sorting and ranges.
    verse_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # The verse's position label: "47", or "5+1" for the first unnumbered verse after 5.
    verse_label: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )

    # NULL for the main text; e.g. "dakshinatya" for southern-recension verses.
    recension: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    # Who speaks the verse, as a stable key such as "krishna" or "arjuna". This is the
    # speaker named by the nearest preceding speaker line ("अर्जुन उवाच"), carried
    # forward, so a narrator quoting someone else keeps the narrator as speaker.
    speaker: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )

    # Canonical reference, e.g. "BG.2.47" or "MBH.1.9.5+1" (PRD §9.1).
    reference: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )

    sort_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    section: Mapped["Section"] = relationship(
        back_populates="verses",
    )

    contents: Mapped[list["VerseContent"]] = relationship(
        back_populates="verse",
        cascade="all, delete-orphan",
    )
