from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260511_000004"
down_revision = "20260511_000003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "multi_exam_batches",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("batch_name", sa.String(length=120), nullable=False),
        sa.Column("source_type", sa.String(length=30), nullable=False),
        sa.Column("student_count", sa.Integer(), nullable=False),
        sa.Column("exam_count", sa.Integer(), nullable=False),
        sa.Column("record_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "multi_exam_scores",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("batch_id", sa.String(length=36), nullable=False),
        sa.Column("exam_name", sa.String(length=120), nullable=False),
        sa.Column("exam_date", sa.DateTime(), nullable=False),
        sa.Column("student_name", sa.String(length=80), nullable=False),
        sa.Column("class_name", sa.String(length=80), nullable=False),
        sa.Column("chinese", sa.Float(), nullable=False),
        sa.Column("math", sa.Float(), nullable=False),
        sa.Column("english", sa.Float(), nullable=False),
        sa.Column("total_score", sa.Float(), nullable=False),
        sa.Column("average_score", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["batch_id"], ["multi_exam_batches.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_multi_exam_scores_batch_id"), "multi_exam_scores", ["batch_id"], unique=False)
    op.create_index(op.f("ix_multi_exam_scores_class_name"), "multi_exam_scores", ["class_name"], unique=False)
    op.create_index(op.f("ix_multi_exam_scores_exam_date"), "multi_exam_scores", ["exam_date"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_multi_exam_scores_exam_date"), table_name="multi_exam_scores")
    op.drop_index(op.f("ix_multi_exam_scores_class_name"), table_name="multi_exam_scores")
    op.drop_index(op.f("ix_multi_exam_scores_batch_id"), table_name="multi_exam_scores")
    op.drop_table("multi_exam_scores")
    op.drop_table("multi_exam_batches")
