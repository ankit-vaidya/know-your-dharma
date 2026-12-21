import uuid
from datetime import datetime

from backend.app.db.base import Base
from sqlalchemy import DateTime, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Scripture(Base):
    __tablename__ = "scriptures"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    # Registered scripture code used in canonical references, e.g. "BG" in BG.2.47
    # (PRD §9.1). Never reused, never changed once published.
    code: Mapped[str] = mapped_column(
        String(32),
        unique=True,
        index=True,
        nullable=False,
    )

    # The canonical numbering system the references follow, e.g.
    # "Gita Press vulgate, 700 verses" (PRD §9.2).
    numbering_system: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    tradition: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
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

    editions: Mapped[list["Edition"]] = relationship(
        back_populates="scripture",
    )

    sections: Mapped[list["Section"]] = relationship(
        back_populates="scripture",
    )