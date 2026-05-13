from __future__ import annotations

import pytest

pytest.importorskip("pydantic")

from backend.app.schemas.trend import MultiExamAnalyzeResponse, TrendAnalysisData


def test_trend_analysis_data() -> None:
    data = TrendAnalysisData(
        overview={"学生人数": 3},
        subject_trend=[],
        class_trend=[],
        student_trend=[],
        improved_students=[],
        declined_students=[],
        risk_students=[],
    )

    assert data.overview == {"学生人数": 3}


def test_multi_exam_analyze_response() -> None:
    response = MultiExamAnalyzeResponse(
        batch_id="trend-1",
        overview={"学生人数": 3},
        subject_trend=[],
        class_trend=[],
        student_trend=[],
        improved_students=[],
        declined_students=[],
        risk_students=[],
    )

    assert response.batch_id == "trend-1"
