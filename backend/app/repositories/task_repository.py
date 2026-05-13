from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.json_utils import dump_json_object
from backend.app.core.types import JsonObject
from backend.app.models.task import AnalysisTask
from backend.app.repositories.task_mapper import build_task_list_items


def create_analysis_task(
    session: Session,
    task_name: str,
    status: str = "PENDING",
    task_type: str = "score_analysis",
    exam_batch_id: str | None = None,
    celery_task_id: str | None = None,
    request_payload: JsonObject | None = None,
) -> AnalysisTask:
    task = AnalysisTask(
        task_name=task_name,
        task_type=task_type,
        status=status,
        exam_batch_id=exam_batch_id,
        celery_task_id=celery_task_id,
        request_payload=dump_json_object(request_payload),
    )
    session.add(task)
    session.flush()
    return task


def update_analysis_task(
    session: Session,
    task_id: str,
    *,
    status: str,
    result_payload: JsonObject | None = None,
    error_message: str | None = None,
    exam_batch_id: str | None = None,
) -> AnalysisTask | None:
    task = session.get(AnalysisTask, task_id)
    if task is None:
        return None

    task.status = status
    task.error_message = error_message
    if exam_batch_id is not None:
        task.exam_batch_id = exam_batch_id
    task.result_payload = dump_json_object(result_payload)
    session.add(task)
    session.flush()
    return task


def get_analysis_task(session: Session, task_id: str) -> AnalysisTask | None:
    return session.get(AnalysisTask, task_id)


def list_analysis_tasks(session: Session, limit: int = 20):
    stmt = select(AnalysisTask).order_by(AnalysisTask.created_at.desc()).limit(limit)
    tasks = session.scalars(stmt).all()
    return build_task_list_items(tasks)


__all__ = [
    "create_analysis_task",
    "update_analysis_task",
    "get_analysis_task",
    "list_analysis_tasks",
]
