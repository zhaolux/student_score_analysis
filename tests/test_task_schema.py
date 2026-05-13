from __future__ import annotations

import pytest

pytest.importorskip("pydantic")

from backend.app.schemas.task import TaskListItem, TaskStatusResponse, TaskSubmitResponse


def test_task_submit_response_fields() -> None:
    response = TaskSubmitResponse(task_id="task-1", status="PENDING", batch_id="batch-1")

    assert response.task_id == "task-1"
    assert response.status == "PENDING"
    assert response.batch_id == "batch-1"


def test_task_status_response_includes_result() -> None:
    response = TaskStatusResponse(
        task_id="task-2",
        status="SUCCESS",
        batch_id="batch-2",
        task_type="score_analysis",
        result_path="reports/demo.xlsx",
        result={"file_path": "reports/demo.xlsx"},
    )

    assert response.task_type == "score_analysis"
    assert response.result_path == "reports/demo.xlsx"
    assert response.result == {"file_path": "reports/demo.xlsx"}


def test_task_list_item_inherits_identity_and_details() -> None:
    item = TaskListItem(
        task_id="task-3",
        status="SUCCESS",
        batch_id="batch-3",
        task_name="任务",
        task_type="score_analysis",
        result_path="reports/demo.xlsx",
        error_message=None,
        created_at="2026-05-13T10:00:00",
        updated_at="2026-05-13T10:01:00",
    )

    assert item.task_name == "任务"
    assert item.created_at == "2026-05-13T10:00:00"
    assert item.task_id == "task-3"
