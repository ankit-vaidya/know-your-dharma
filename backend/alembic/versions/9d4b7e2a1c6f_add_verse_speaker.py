"""add verse speaker

Revision ID: 9d4b7e2a1c6f
Revises: 5c2e8b1f4a7d
Create Date: 2026-12-23

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "9d4b7e2a1c6f"
down_revision: str | Sequence[str] | None = "5c2e8b1f4a7d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("verses", sa.Column("speaker", sa.String(length=64), nullable=True))
    op.create_index(op.f("ix_verses_speaker"), "verses", ["speaker"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_verses_speaker"), table_name="verses")
    op.drop_column("verses", "speaker")
