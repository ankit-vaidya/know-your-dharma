"""canonical references, verse labels and edition rights

Adds scripture codes and numbering systems, makes section and verse references
unique, adds verse labels and recensions (PRD §9.1-9.2), and adds the
edition_rights table (PRD §48.2).

scriptures.code is added as NOT NULL with no default: codes must be chosen by a
person, so if scriptures rows already exist this migration fails and asks for them.

Revision ID: 5c2e8b1f4a7d
Revises: 8409533e0e41
Create Date: 2026-12-21

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "5c2e8b1f4a7d"
down_revision: str | Sequence[str] | None = "8409533e0e41"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # scriptures
    op.add_column("scriptures", sa.Column("code", sa.String(length=32), nullable=False))
    op.add_column("scriptures", sa.Column("numbering_system", sa.Text(), nullable=True))
    op.create_index(op.f("ix_scriptures_code"), "scriptures", ["code"], unique=True)

    # sections: references are unique across the platform
    op.drop_index(op.f("ix_sections_reference"), table_name="sections")
    op.create_index(op.f("ix_sections_reference"), "sections", ["reference"], unique=True)

    # verses: label + recension, unique reference
    op.add_column("verses", sa.Column("verse_label", sa.String(length=32), nullable=True))
    op.add_column("verses", sa.Column("recension", sa.String(length=50), nullable=True))
    op.execute("UPDATE verses SET verse_label = verse_number::text")
    op.alter_column("verses", "verse_label", nullable=False)
    op.create_unique_constraint(
        "uq_verses_section_label", "verses", ["section_id", "verse_label"]
    )
    op.create_check_constraint(
        "ck_verses_verse_label_format",
        "verses",
        r"verse_label ~ '^(0|[1-9][0-9]*)(\+[1-9][0-9]*)?$'",
    )
    op.create_check_constraint(
        "ck_verses_label_matches_number",
        "verses",
        "split_part(verse_label, '+', 1)::integer = verse_number",
    )
    op.drop_index(op.f("ix_verses_reference"), table_name="verses")
    op.create_index(op.f("ix_verses_reference"), "verses", ["reference"], unique=True)

    # edition_rights
    op.create_table(
        "edition_rights",
        sa.Column("edition_id", sa.Uuid(), nullable=False),
        sa.Column(
            "rights_status", sa.String(length=32), server_default="pending", nullable=False
        ),
        sa.Column("licence", sa.String(length=255), nullable=True),
        sa.Column("evidence_uri", sa.String(length=2048), nullable=True),
        sa.Column(
            "display_policy", sa.String(length=32), server_default="none", nullable=False
        ),
        sa.Column(
            "page_image_allowed", sa.Boolean(), server_default="false", nullable=False
        ),
        sa.Column("attribution_text", sa.Text(), nullable=True),
        sa.Column("decided_by", sa.Uuid(), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.CheckConstraint(
            "rights_status IN ('public_domain', 'open_licence', 'permission_granted', "
            "'pending', 'internal_only', 'withdrawn')",
            name="ck_edition_rights_status",
        ),
        sa.CheckConstraint(
            "display_policy IN ('full_text', 'excerpt_only', 'metadata_only', 'none')",
            name="ck_edition_rights_display_policy",
        ),
        sa.ForeignKeyConstraint(["edition_id"], ["editions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["decided_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("edition_id"),
    )


def downgrade() -> None:
    op.drop_table("edition_rights")

    op.drop_index(op.f("ix_verses_reference"), table_name="verses")
    op.create_index(op.f("ix_verses_reference"), "verses", ["reference"], unique=False)
    op.drop_constraint("ck_verses_label_matches_number", "verses", type_="check")
    op.drop_constraint("ck_verses_verse_label_format", "verses", type_="check")
    op.drop_constraint("uq_verses_section_label", "verses", type_="unique")
    op.drop_column("verses", "recension")
    op.drop_column("verses", "verse_label")

    op.drop_index(op.f("ix_sections_reference"), table_name="sections")
    op.create_index(op.f("ix_sections_reference"), "sections", ["reference"], unique=False)

    op.drop_index(op.f("ix_scriptures_code"), table_name="scriptures")
    op.drop_column("scriptures", "numbering_system")
    op.drop_column("scriptures", "code")
