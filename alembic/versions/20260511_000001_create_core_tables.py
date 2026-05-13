from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260511_000001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "exam_batches",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("batch_name", sa.String(length=120), nullable=False),
        sa.Column("source_type", sa.String(length=30), nullable=False),
        sa.Column("student_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "analysis_tasks",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("task_name", sa.String(length=80), nullable=False),
        sa.Column("task_type", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("exam_batch_id", sa.String(length=36), nullable=True),
        sa.Column("celery_task_id", sa.String(length=120), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("result_payload", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["exam_batch_id"], ["exam_batches.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_analysis_tasks_celery_task_id"), "analysis_tasks", ["celery_task_id"], unique=True)
    op.create_index(op.f("ix_analysis_tasks_exam_batch_id"), "analysis_tasks", ["exam_batch_id"], unique=False)
    op.create_index(op.f("ix_analysis_tasks_status"), "analysis_tasks", ["status"], unique=False)

    op.create_table(
        "student_scores",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("exam_batch_id", sa.String(length=36), nullable=False),
        sa.Column("student_name", sa.String(length=80), nullable=False),
        sa.Column("class_name", sa.String(length=80), nullable=False),
        sa.Column("chinese", sa.Float(), nullable=False),
        sa.Column("math", sa.Float(), nullable=False),
        sa.Column("english", sa.Float(), nullable=False),
        sa.Column("total_score", sa.Float(), nullable=False),
        sa.Column("average_score", sa.Float(), nullable=False),
        sa.Column("class_rank", sa.Integer(), nullable=False),
        sa.Column("grade_rank", sa.Integer(), nullable=False),
        sa.Column("risk_flags", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["exam_batch_id"], ["exam_batches.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_student_scores_class_name"), "student_scores", ["class_name"], unique=False)
    op.create_index(op.f("ix_student_scores_exam_batch_id"), "student_scores", ["exam_batch_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_student_scores_exam_batch_id"), table_name="student_scores")
    op.drop_index(op.f("ix_student_scores_class_name"), table_name="student_scores")
    op.drop_table("student_scores")
    op.drop_index(op.f("ix_analysis_tasks_status"), table_name="analysis_tasks")
    op.drop_index(op.f("ix_analysis_tasks_exam_batch_id"), table_name="analysis_tasks")
    op.drop_index(op.f("ix_analysis_tasks_celery_task_id"), table_name="analysis_tasks")
    op.drop_table("analysis_tasks")
    op.drop_table("exam_batches")
