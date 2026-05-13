from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base


class AnalysisTask(Base):
    __tablename__ = "analysis_tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    task_name: Mapped[str] = mapped_column(String(80), nullable=False)
    task_type: Mapped[str] = mapped_column(String(40), nullable=False, default="score_analysis")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDING", index=True)
    exam_batch_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("exam_batches.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    celery_task_id: Mapped[str | None] = mapped_column(String(120), nullable=True, unique=True, index=True)
    request_payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    result_payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    exam_batch: Mapped["ExamBatch | None"] = relationship(back_populates="tasks")
