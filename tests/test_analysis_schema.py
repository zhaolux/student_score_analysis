from __future__ import annotations

import pytest

pytest.importorskip("pydantic")

from backend.app.schemas.analysis import AnalyzeScoresRequest, AnalyzeScoresResponse, MultiExamAnalyzeRequest, UploadAnalysisResponse
from backend.app.schemas.score import MultiExamScoreItem, ScoreItem
from backend.app.schemas.task import TaskSubmitResponse


def test_analyze_scores_request_and_response() -> None:
    request = AnalyzeScoresRequest(
        batch_name="一模",
        records=[
            ScoreItem.model_validate({"姓名": "张三", "班级": "高一(1)班", "语文": 90, "数学": 91, "英语": 92}),
        ],
    )
    response = AnalyzeScoresResponse(
        batch_id="batch-1",
        summary={"平均分": 91.0},
        class_summary=[],
        weak_students=[],
    )

    assert request.batch_name == "一模"
    assert response.batch_id == "batch-1"


def test_upload_analysis_response_includes_task_or_analysis() -> None:
    task = TaskSubmitResponse(task_id="task-1", status="PENDING", batch_id="batch-1")
    analysis = AnalyzeScoresResponse(batch_id="batch-1", summary={"平均分": 91.0}, class_summary=[], weak_students=[])
    response = UploadAnalysisResponse(filename="demo.xlsx", record_count=1, task=task, analysis=analysis)

    assert response.filename == "demo.xlsx"
    assert response.task is not None
    assert response.analysis is not None


def test_multi_exam_analyze_request() -> None:
    request = MultiExamAnalyzeRequest(
        records=[
            MultiExamScoreItem.model_validate(
                {
                    "考试名称": "第一次月考",
                    "考试日期": "2026-05-01",
                    "姓名": "张三",
                    "班级": "高一(1)班",
                    "语文": 90,
                    "数学": 91,
                    "英语": 92,
                }
            )
        ]
    )

    assert len(request.records) == 1
