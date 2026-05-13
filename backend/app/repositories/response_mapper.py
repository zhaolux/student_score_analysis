from __future__ import annotations

from collections.abc import Iterable
from typing import Callable, TypeVar

import pandas as pd

from backend.app.models.exam import ExamBatch, MultiExamBatch
from backend.app.schemas.batch import BatchDetailResponse, BatchListItem, BatchScoreItem
from backend.app.schemas.batch import MultiExamBatchDetailResponse, MultiExamBatchListItem

T = TypeVar("T")
U = TypeVar("U")


def _build_items(items: Iterable[T], builder: Callable[[T], U]) -> list[U]:
    return [builder(item) for item in items]


def build_exam_batch_list_item(batch: ExamBatch) -> BatchListItem:
    return BatchListItem(
        id=batch.id,
        batch_name=batch.batch_name,
        source_type=batch.source_type,
        student_count=batch.student_count,
        created_at=batch.created_at.isoformat(),
    )


def build_exam_batch_list_items(batches: Iterable[ExamBatch]) -> list[BatchListItem]:
    return _build_items(batches, build_exam_batch_list_item)


def build_exam_batch_detail_response(batch: ExamBatch) -> BatchDetailResponse:
    scores = sorted(batch.scores, key=lambda item: item.grade_rank)
    return BatchDetailResponse(
        id=batch.id,
        batch_name=batch.batch_name,
        source_type=batch.source_type,
        student_count=batch.student_count,
        created_at=batch.created_at.isoformat(),
        scores=[
            BatchScoreItem(
                id=score.id,
                student_name=score.student_name,
                class_name=score.class_name,
                chinese=score.chinese,
                math=score.math,
                english=score.english,
                total_score=score.total_score,
                average_score=score.average_score,
                class_rank=score.class_rank,
                grade_rank=score.grade_rank,
                risk_flags=score.risk_flags,
            )
            for score in scores
        ],
    )


def build_multi_exam_batch_list_item(batch: MultiExamBatch) -> MultiExamBatchListItem:
    return MultiExamBatchListItem(
        id=batch.id,
        batch_name=batch.batch_name,
        source_type=batch.source_type,
        student_count=batch.student_count,
        exam_count=batch.exam_count,
        record_count=batch.record_count,
        created_at=batch.created_at.isoformat(),
    )


def build_multi_exam_batch_list_items(batches: Iterable[MultiExamBatch]) -> list[MultiExamBatchListItem]:
    return _build_items(batches, build_multi_exam_batch_list_item)


def build_multi_exam_batch_overview(batch: MultiExamBatch, prepared_df: pd.DataFrame) -> dict[str, object]:
    return {
        "学生人数": batch.student_count,
        "班级数量": prepared_df["班级"].nunique(),
        "考试次数": batch.exam_count,
        "数据记录数": batch.record_count,
    }


def build_multi_exam_batch_detail_response(
    batch: MultiExamBatch,
    prepared_df: pd.DataFrame,
    subject_trend_df: pd.DataFrame,
    class_trend_df: pd.DataFrame,
    student_trend_df: pd.DataFrame,
    improved_df: pd.DataFrame,
    declined_df: pd.DataFrame,
    risk_students: list[dict[str, object]],
) -> MultiExamBatchDetailResponse:
    return MultiExamBatchDetailResponse(
        id=batch.id,
        batch_name=batch.batch_name,
        source_type=batch.source_type,
        student_count=batch.student_count,
        exam_count=batch.exam_count,
        record_count=batch.record_count,
        created_at=batch.created_at.isoformat(),
        overview=build_multi_exam_batch_overview(batch, prepared_df),
        subject_trend=subject_trend_df.to_dict(orient="records"),
        class_trend=class_trend_df.to_dict(orient="records"),
        student_trend=student_trend_df.to_dict(orient="records"),
        improved_students=improved_df.to_dict(orient="records"),
        declined_students=declined_df.to_dict(orient="records"),
        risk_students=risk_students,
    )
