from __future__ import annotations

from types import SimpleNamespace

import pytest

pytest.importorskip("pandas")
pytest.importorskip("pydantic")

import pandas as pd

from backend.app.repositories.response_mapper import (
    build_exam_batch_detail_response,
    build_exam_batch_list_items,
    build_multi_exam_batch_detail_response,
    build_multi_exam_batch_list_items,
    build_multi_exam_batch_overview,
)


def test_build_exam_batch_response_helpers() -> None:
    batch = SimpleNamespace(
        id="batch-1",
        batch_name="期中考试",
        source_type="manual",
        student_count=2,
        created_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:00:00"),
        scores=[
            SimpleNamespace(
                id=2,
                student_name="李四",
                class_name="高一(2)班",
                chinese=88,
                math=90,
                english=91,
                total_score=269,
                average_score=89.67,
                class_rank=2,
                grade_rank=2,
                risk_flags=None,
            ),
            SimpleNamespace(
                id=1,
                student_name="张三",
                class_name="高一(1)班",
                chinese=95,
                math=96,
                english=97,
                total_score=288,
                average_score=96.0,
                class_rank=1,
                grade_rank=1,
                risk_flags="math_failed",
            ),
        ],
    )

    list_items = build_exam_batch_list_items([batch])
    detail = build_exam_batch_detail_response(batch)

    assert list_items[0].batch_name == "期中考试"
    assert [item.grade_rank for item in detail.scores] == [1, 2]


def test_build_multi_exam_batch_response_helpers() -> None:
    batch = SimpleNamespace(
        id="multi-1",
        batch_name="多次考试分析",
        source_type="upload",
        student_count=2,
        exam_count=2,
        record_count=4,
        created_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:00:00"),
    )
    frame = pd.DataFrame(
        [
            {"考试名称": "期中", "考试日期": "2026-05-01", "姓名": "张三", "班级": "高一(1)班"},
            {"考试名称": "期末", "考试日期": "2026-05-10", "姓名": "张三", "班级": "高一(1)班"},
        ]
    )
    trend_df = pd.DataFrame([{"考试名称": "期中", "总分": 280}])
    class_trend_df = pd.DataFrame([{"班级": "高一(1)班", "总分": 280}])
    student_trend_df = pd.DataFrame([{"姓名": "张三", "总分": 280}])
    improved_df = pd.DataFrame([{"姓名": "张三"}])
    declined_df = pd.DataFrame([{"姓名": "李四"}])

    list_items = build_multi_exam_batch_list_items([batch])
    overview = build_multi_exam_batch_overview(batch, frame)
    detail = build_multi_exam_batch_detail_response(
        batch=batch,
        prepared_df=frame,
        subject_trend_df=trend_df,
        class_trend_df=class_trend_df,
        student_trend_df=student_trend_df,
        improved_df=improved_df,
        declined_df=declined_df,
        risk_students=[{"姓名": "张三"}],
    )

    assert list_items[0].record_count == 4
    assert overview["考试次数"] == 2
    assert detail.risk_students[0]["姓名"] == "张三"
