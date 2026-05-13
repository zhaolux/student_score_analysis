from __future__ import annotations

import pytest

pytest.importorskip("pydantic")

from backend.app.schemas.batch import (
    BatchDetailResponse,
    BatchListItem,
    BatchScoreItem,
    MultiExamBatchDetailResponse,
    MultiExamBatchListItem,
)


def test_batch_detail_schema() -> None:
    detail = BatchDetailResponse(
        id="batch-1",
        batch_name="一模",
        source_type="manual",
        student_count=1,
        created_at="2026-05-13T10:00:00",
        scores=[
            BatchScoreItem(
                id=1,
                student_name="张三",
                class_name="高一(1)班",
                chinese=90,
                math=91,
                english=92,
                total_score=273,
                average_score=91,
                class_rank=1,
                grade_rank=1,
            )
        ],
    )

    assert detail.batch_name == "一模"
    assert detail.scores[0].student_name == "张三"


def test_multi_exam_batch_schema() -> None:
    item = MultiExamBatchListItem(
        id="trend-1",
        batch_name="趋势批次",
        source_type="upload",
        student_count=3,
        exam_count=2,
        record_count=6,
        created_at="2026-05-13T10:00:00",
    )

    detail = MultiExamBatchDetailResponse(
        id="trend-1",
        batch_name="趋势批次",
        source_type="upload",
        student_count=3,
        exam_count=2,
        record_count=6,
        created_at="2026-05-13T10:00:00",
        overview={"学生人数": 3},
        subject_trend=[],
        class_trend=[],
        student_trend=[],
        improved_students=[],
        declined_students=[],
        risk_students=[],
    )

    assert item.exam_count == 2
    assert detail.overview == {"学生人数": 3}
