from __future__ import annotations

from types import SimpleNamespace

from backend.app.services.task_service import build_export_task_submission_context, build_task_submission_context
from backend.app.services.task_contexts import TaskSubmissionBase
from backend.app.services.task_service import submit_analysis_task


class DummySession:
    def __init__(self) -> None:
        self.added = []
        self.committed = False

    def add(self, obj) -> None:
        self.added.append(obj)

    def commit(self) -> None:
        self.committed = True


class DummyDelayResult:
    def __init__(self, task_id: str) -> None:
        self.id = task_id


class DummyCeleryTask:
    def __init__(self) -> None:
        self.calls = []

    def delay(self, task_id: str, *args):
        self.calls.append((task_id, args))
        return DummyDelayResult("celery-123")


def test_submit_analysis_task_creates_audited_pending_task(monkeypatch) -> None:
    created = []
    audit_calls = []

    def fake_create_analysis_task(**kwargs):
        created.append(kwargs)
        return SimpleNamespace(
            id="task-001",
            celery_task_id=None,
            task_name=kwargs["task_name"],
            task_type=kwargs["task_type"],
            exam_batch_id=kwargs.get("batch_id"),
        )

    def fake_log_audit_event(session, **kwargs):
        audit_calls.append((session, kwargs))

    monkeypatch.setattr(
        "backend.app.services.task_service.create_analysis_task",
        fake_create_analysis_task,
    )
    monkeypatch.setattr(
        "backend.app.services.task_service.log_audit_event",
        fake_log_audit_event,
    )

    session = DummySession()
    celery_task = DummyCeleryTask()
    context = TaskSubmissionBase(
        task_name="测试任务",
        task_type="score_analysis",
        celery_task=celery_task,
        celery_args=["batch-a", [{"姓名": "张三"}]],
        actor="admin",
        audit_action="submit_async_analysis",
        batch_id="batch-001",
        request_payload={"batch_name": "测试任务"},
        audit_detail={"record_count": 1},
    )
    response = submit_analysis_task(
        session,
        context,
    )

    assert response.task_id == "task-001"
    assert response.status == "PENDING"
    assert response.batch_id == "batch-001"
    assert session.committed is True
    assert len(session.added) == 1
    assert session.added[0].celery_task_id == "celery-123"
    assert created[0]["status"] == "PENDING"
    assert created[0]["task_name"] == "测试任务"
    assert audit_calls[0][1]["resource_type"] == "analysis_task"
    assert audit_calls[0][1]["detail"] == {"record_count": 1}
    assert celery_task.calls == [("task-001", ("batch-a", [{"姓名": "张三"}]))]


def test_task_submission_context_holds_payload() -> None:
    context = TaskSubmissionBase(
        task_name="测试任务",
        task_type="score_analysis",
        celery_task=DummyCeleryTask().delay,
        celery_args=["batch-a"],
        actor="admin",
        audit_action="submit_async_analysis",
    )

    assert context.task_name == "测试任务"
    assert context.resource_type == "analysis_task"


def test_submit_analysis_task_accepts_context(monkeypatch) -> None:
    created = []
    audit_calls = []

    def fake_create_analysis_task(**kwargs):
        created.append(kwargs)
        return SimpleNamespace(
            id="task-002",
            celery_task_id=None,
            task_name=kwargs["task_name"],
            task_type=kwargs["task_type"],
            exam_batch_id=kwargs.get("batch_id"),
        )

    def fake_log_audit_event(session, **kwargs):
        audit_calls.append((session, kwargs))

    monkeypatch.setattr(
        "backend.app.services.task_service.create_analysis_task",
        fake_create_analysis_task,
    )
    monkeypatch.setattr(
        "backend.app.services.task_service.log_audit_event",
        fake_log_audit_event,
    )

    session = DummySession()
    celery_task = DummyCeleryTask()
    context = TaskSubmissionBase(
        task_name="上下文任务",
        task_type="score_analysis",
        celery_task=celery_task,
        celery_args=["batch-b"],
        actor="admin",
        audit_action="submit_async_analysis",
        batch_id="batch-b",
    )
    response = submit_analysis_task(
        session,
        context,
    )

    assert response.task_id == "task-002"
    assert created[0]["task_name"] == "上下文任务"
    assert celery_task.calls == [("task-002", ("batch-b",))]
    assert audit_calls[0][1]["resource_id"] == "task-002"


def test_build_task_submission_context() -> None:
    celery_task = DummyCeleryTask()
    context = build_task_submission_context(
        task_name="分析任务",
        task_type="score_analysis",
        celery_task=celery_task,
        celery_args=["batch-1"],
        actor="admin",
        audit_action="submit_async_analysis",
        request_payload={"batch_name": "一模"},
        audit_detail={"record_count": 1},
        batch_id="batch-1",
    )

    assert context.task_name == "分析任务"
    assert context.batch_id == "batch-1"
    assert context.request_payload == {"batch_name": "一模"}


def test_build_export_task_submission_context() -> None:
    context = build_export_task_submission_context(
        task_name="导出任务",
        task_type="single_report_export",
        celery_task=DummyCeleryTask(),
        celery_args=["batch-1"],
        actor="admin",
        audit_action="export_single_report",
        request_payload={"batch_id": "batch-1"},
        audit_detail={"batch_id": "batch-1"},
        batch_id="batch-1",
    )

    assert context.task_type == "single_report_export"
    assert context.batch_id == "batch-1"
