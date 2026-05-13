from __future__ import annotations

from types import SimpleNamespace

from backend.app.services.task_state_service import build_task_status_response, get_task_result_path, load_task_payload


def test_load_task_payload_handles_invalid_json() -> None:
    assert load_task_payload(None) == {}
    assert load_task_payload("") == {}
    assert load_task_payload("not-json") == {}
    assert load_task_payload('["not", "a", "dict"]') == {}


def test_get_task_result_path_extracts_file_path() -> None:
    assert get_task_result_path(None) is None
    assert get_task_result_path('{"file_path": "reports/demo.xlsx"}') == "reports/demo.xlsx"
    assert get_task_result_path('{"other": 1}') is None


def test_build_task_status_response() -> None:
    task = SimpleNamespace(
        id="task-1",
        task_type="score_analysis",
        status="SUCCESS",
        exam_batch_id="batch-1",
        result_payload='{"file_path": "reports/demo.xlsx", "summary": {"平均分": 90}}',
    )

    response = build_task_status_response(task)

    assert response.task_id == "task-1"
    assert response.result_path == "reports/demo.xlsx"
    assert response.result == {"file_path": "reports/demo.xlsx", "summary": {"平均分": 90}}
