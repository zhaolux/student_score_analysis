from __future__ import annotations

from types import SimpleNamespace

import pytest

pytest.importorskip("sqlalchemy")
pytest.importorskip("fastapi")

from fastapi import HTTPException

from backend.app.services.task_contexts import TaskRetryBase, TaskSubmissionBase
from backend.app.services.task_retry_service import retry_analysis_task
from backend.app.services.task_service import build_retry_task_submission_context


class DummySession:
    pass


def test_retry_analysis_task_rejects_unknown_type(monkeypatch) -> None:
    task = SimpleNamespace(
        id="task-1",
        task_name="未知任务",
        task_type="unknown",
        status="FAILURE",
        request_payload='{"foo": "bar"}',
        exam_batch_id=None,
    )

    with pytest.raises(HTTPException) as exc_info:
        retry_analysis_task(DummySession(), task, actor="admin")

    assert exc_info.value.status_code == 400
    assert "不支持重试该任务类型" in str(exc_info.value.detail)


def test_retry_analysis_task_dispatches_score_analysis(monkeypatch) -> None:
    submitted = {}

    def fake_submit_analysis_task(session, context):
        submitted["session"] = session
        submitted["context"] = context
        return SimpleNamespace(task_id="new-task-1")

    monkeypatch.setattr(
        "backend.app.services.task_retry_service.submit_analysis_task",
        fake_submit_analysis_task,
    )

    task = SimpleNamespace(
        id="task-1",
        task_name="成绩分析",
        task_type="score_analysis",
        status="FAILURE",
        request_payload='{"batch_name": "一模", "records": [{"姓名": "张三"}]}',
        exam_batch_id="batch-1",
    )

    response = retry_analysis_task(DummySession(), task, actor="admin")

    assert response.task_id == "new-task-1"
    assert submitted["context"].task_name == "成绩分析（重试）"
    assert submitted["context"].celery_args == ["一模", [{"姓名": "张三"}]]
    assert submitted["context"].audit_action == "retry_score_analysis"


def test_task_retry_base_to_submit_kwargs() -> None:
    context = TaskRetryBase(
        task_name="成绩分析（重试）",
        task_type="score_analysis",
        celery_task=lambda *args, **kwargs: None,
        celery_args=["一模", [{"姓名": "张三"}]],
        actor="admin",
        audit_action="retry_score_analysis",
        resource_id="task-1",
        batch_id="batch-1",
        audit_detail={"retry_of": "task-1"},
    )

    submit_kwargs = context.to_submit_kwargs(actor="admin", request_payload={"batch_name": "一模"})

    assert submit_kwargs["actor"] == "admin"
    assert submit_kwargs["batch_id"] == "batch-1"
    assert submit_kwargs["request_payload"] == {"batch_name": "一模"}


def test_task_submission_base_to_submit_kwargs() -> None:
    base = TaskSubmissionBase(
        task_name="任务",
        task_type="score_analysis",
        celery_task=lambda *args, **kwargs: None,
        celery_args=["a"],
        actor="admin",
        audit_action="submit",
    )

    kwargs = base.to_submit_kwargs()

    assert kwargs["task_name"] == "任务"
    assert kwargs["audit_action"] == "submit"


def test_task_retry_base_to_submit_kwargs() -> None:
    retry_base = TaskRetryBase(
        task_name="任务（重试）",
        task_type="score_analysis",
        celery_task=lambda *args, **kwargs: None,
        celery_args=["a"],
        actor="admin",
        audit_action="retry",
        resource_id="task-1",
    )

    kwargs = retry_base.to_submit_kwargs(actor="admin", request_payload={"batch_name": "一模"})

    assert kwargs["resource_id"] == "task-1"
    assert kwargs["request_payload"] == {"batch_name": "一模"}


def test_build_retry_task_submission_context() -> None:
    context = build_retry_task_submission_context(
        resource_id="task-9",
        task_name="重试任务",
        task_type="score_analysis",
        celery_task=lambda *args, **kwargs: None,
        celery_args=["一模", [{"姓名": "张三"}]],
        actor="admin",
        audit_action="retry_score_analysis",
        batch_id="batch-9",
        audit_detail={"retry_of": "task-9"},
    )

    assert context.resource_id == "task-9"
    assert context.batch_id == "batch-9"
