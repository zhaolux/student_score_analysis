from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260511_000002"
down_revision = "20260511_000001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("analysis_tasks", sa.Column("request_payload", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("analysis_tasks", "request_payload")
