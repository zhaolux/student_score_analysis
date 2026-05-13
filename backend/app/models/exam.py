from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base

if TYPE_CHECKING:
    from backend.app.models.task import AnalysisTask


class ExamBatch(Base):
    __tablename__ = "exam_batches"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    batch_name: Mapped[str] = mapped_column(String(120), nullable=False)
    source_type: Mapped[str] = mapped_column(String(30), nullable=False, default="manual")
    student_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    scores: Mapped[list["StudentScore"]] = relationship(
        back_populates="exam_batch",
        cascade="all, delete-orphan",
    )
    tasks: Mapped[list["AnalysisTask"]] = relationship(back_populates="exam_batch")


class StudentScore(Base):
    __tablename__ = "student_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exam_batch_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("exam_batches.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_name: Mapped[str] = mapped_column(String(80), nullable=False)
    class_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    chinese: Mapped[float] = mapped_column(Float, nullable=False)
    math: Mapped[float] = mapped_column(Float, nullable=False)
    english: Mapped[float] = mapped_column(Float, nullable=False)
    total_score: Mapped[float] = mapped_column(Float, nullable=False)
    average_score: Mapped[float] = mapped_column(Float, nullable=False)
    class_rank: Mapped[int] = mapped_column(Integer, nullable=False)
    grade_rank: Mapped[int] = mapped_column(Integer, nullable=False)
    risk_flags: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    exam_batch: Mapped["ExamBatch"] = relationship(back_populates="scores")


class MultiExamBatch(Base):
    __tablename__ = "multi_exam_batches"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    batch_name: Mapped[str] = mapped_column(String(120), nullable=False)
    source_type: Mapped[str] = mapped_column(String(30), nullable=False, default="manual")
    student_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    exam_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    record_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    scores: Mapped[list["MultiExamScore"]] = relationship(
        back_populates="batch",
        cascade="all, delete-orphan",
    )


class MultiExamScore(Base):
    __tablename__ = "multi_exam_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    batch_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("multi_exam_batches.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    exam_name: Mapped[str] = mapped_column(String(120), nullable=False)
    exam_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    student_name: Mapped[str] = mapped_column(String(80), nullable=False)
    class_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    chinese: Mapped[float] = mapped_column(Float, nullable=False)
    math: Mapped[float] = mapped_column(Float, nullable=False)
    english: Mapped[float] = mapped_column(Float, nullable=False)
    total_score: Mapped[float] = mapped_column(Float, nullable=False)
    average_score: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    batch: Mapped["MultiExamBatch"] = relationship(back_populates="scores")
