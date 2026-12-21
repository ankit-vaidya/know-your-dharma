import uuid
from datetime import datetime

from backend.app.db.base import Base
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

# PRD §48.2
RIGHTS_STATUSES = (
    "public_domain",
    "open_licence",
    "permission_granted",
    "pending",
    "internal_only",
    "withdrawn",
)

DISPLAY_POLICIES = (
    "full_text",
    "excerpt_only",
    "metadata_only",
    "none",
)

# Only these statuses may ever be shown to public users (PRD §48.3).
PUBLIC_RIGHTS_STATUSES = ("public_domain", "open_licence", "permission_granted")


def _in_list(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(v) for v in values)})"


class EditionRights(Base):
    """Rights record for an edition. Required before any of its content is public."""

    __tablename__ = "edition_rights"

    __table_args__ = (
        CheckConstraint(
            _in_list("rights_status", RIGHTS_STATUSES),
            name="ck_edition_rights_status",
        ),
        CheckConstraint(
            _in_list("display_policy", DISPLAY_POLICIES),
            name="ck_edition_rights_display_policy",
        ),
    )

    edition_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("editions.id", ondelete="CASCADE"),
        primary_key=True,
    )

    # Defaults are the safe choice: nothing is shown until someone decides.
    rights_status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default="pending",
    )

    # e.g. "CC BY-SA 4.0", "PD (author d. 1890)", or a reference to a permission letter.
    licence: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Permission letter, licence text or public-domain determination (private storage).
    evidence_uri: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )

    display_policy: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default="none",
    )

    page_image_allowed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="false",
    )

    # Credit line shown with every citation.
    attribution_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    decided_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    decided_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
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

    edition: Mapped["Edition"] = relationship(
        back_populates="rights",
    )
