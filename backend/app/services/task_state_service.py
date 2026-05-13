from __future__ import annotations

from typing import Protocol

from backend.app.core.types import JsonObject
from backend.app.core.json_utils import load_json_object, load_json_object_list
from backend.app.schemas.task import TaskStatusResponse


class TaskStateLike(Protocol):
    id: str
    task_type: str
    status: str
    exam_batch_id: str | None
    result_payload: str | None


def build_task_status_response(task: TaskStateLike) -> TaskStatusResponse:
    result_payload = load_task_result(task.result_payload)
    return TaskStatusResponse(
        task_id=task.id,
        task_type=task.task_type,
        status=task.status,
        batch_id=task.exam_batch_id,
        result_path=get_task_result_path(task.result_payload),
        result=result_payload if task.status == "SUCCESS" else None,
    )


def _load_json_object(raw_json: str | None) -> JsonObject:
    return load_json_object(raw_json)


def load_task_payload(raw_payload: str | None) -> JsonObject:
    return _load_json_object(raw_payload)


def load_task_result(raw_result: str | None) -> JsonObject:
    return _load_json_object(raw_result)


def get_task_result_path(raw_result: str | None) -> str | None:
    return load_task_result(raw_result).get("file_path") or None


def load_task_result_items(raw_result: str | None) -> list[JsonObject]:
    return load_json_object_list(raw_result)
