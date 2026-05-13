from __future__ import annotations

from collections.abc import Iterable
from typing import Callable, TypeVar

from backend.app.models.task import AnalysisTask
from backend.app.schemas.task import TaskListItem
from backend.app.services.task_state_service import get_task_result_path

T = TypeVar("T")
U = TypeVar("U")


def _build_items(items: Iterable[T], builder: Callable[[T], U]) -> list[U]:
    return [builder(item) for item in items]


def build_task_list_item(task: AnalysisTask) -> TaskListItem:
    return TaskListItem(
        task_id=task.id,
        task_name=task.task_name,
        task_type=task.task_type,
        status=task.status,
        batch_id=task.exam_batch_id,
        result_path=get_task_result_path(task.result_payload),
        error_message=task.error_message,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
    )


def build_task_list_items(tasks: Iterable[AnalysisTask]) -> list[TaskListItem]:
    return _build_items(tasks, build_task_list_item)
