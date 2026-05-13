from __future__ import annotations

from types import SimpleNamespace

import pytest

pytest.importorskip("sqlalchemy")

from backend.app.repositories.task_repository import list_analysis_tasks


class DummyResult:
    def __init__(self, tasks) -> None:
        self._tasks = tasks

    def all(self):
        return self._tasks


class DummySession:
    def __init__(self, tasks) -> None:
        self._tasks = tasks

    def scalars(self, stmt):  # noqa: ARG002
        return DummyResult(self._tasks)


def test_list_analysis_tasks_extracts_result_path_and_ignores_bad_json() -> None:
    tasks = [
        SimpleNamespace(
            id="task-1",
            task_name="导出报告",
            task_type="single_report_export",
            status="SUCCESS",
            exam_batch_id="batch-1",
            result_payload='{"file_path": "reports/demo.xlsx"}',
            error_message=None,
            created_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:00:00"),
            updated_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:01:00"),
        ),
        SimpleNamespace(
            id="task-2",
            task_name="坏数据",
            task_type="single_report_export",
            status="FAILED",
            exam_batch_id=None,
            result_payload="not-json",
            error_message="boom",
            created_at=SimpleNamespace(isoformat=lambda: "2026-05-12T11:00:00"),
            updated_at=SimpleNamespace(isoformat=lambda: "2026-05-12T11:01:00"),
        ),
    ]

    items = list_analysis_tasks(DummySession(tasks), limit=2)

    assert items[0].result_path == "reports/demo.xlsx"
    assert items[1].result_path is None
