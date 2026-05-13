from __future__ import annotations

from sqlalchemy.orm import Session

from backend.app.core.types import JsonObject
from backend.app.repositories.task_repository import create_analysis_task
from backend.app.services.audit_service import log_audit_event
from backend.app.services.task_contexts import CeleryTaskLike, TaskRetryBase, TaskSubmissionBase
from backend.app.schemas.task import TaskSubmitResponse


def build_task_submission_context(
    *,
    task_name: str,
    task_type: str,
    celery_task: CeleryTaskLike,
    celery_args: list[object],
    actor: str,
    audit_action: str,
    request_payload: JsonObject | None = None,
    audit_detail: JsonObject | None = None,
    batch_id: str | None = None,
    resource_type: str = "analysis_task",
    resource_id: str | None = None,
) -> TaskSubmissionBase:
    return TaskSubmissionBase(
        task_name=task_name,
        task_type=task_type,
        celery_task=celery_task,
        celery_args=celery_args,
        actor=actor,
        audit_action=audit_action,
        resource_type=resource_type,
        resource_id=resource_id,
        batch_id=batch_id,
        request_payload=request_payload,
        audit_detail=audit_detail,
    )


def build_export_task_submission_context(
    *,
    task_name: str,
    task_type: str,
    celery_task: CeleryTaskLike,
    celery_args: list[object],
    actor: str,
    audit_action: str,
    request_payload: JsonObject,
    audit_detail: JsonObject,
    batch_id: str | None = None,
    ) -> TaskSubmissionBase:
    return build_task_submission_context(
        task_name=task_name,
        task_type=task_type,
        celery_task=celery_task,
        celery_args=celery_args,
        actor=actor,
        audit_action=audit_action,
        request_payload=request_payload,
        audit_detail=audit_detail,
        batch_id=batch_id,
    )


def build_retry_task_submission_context(
    *,
    task_name: str,
    task_type: str,
    celery_task: CeleryTaskLike,
    celery_args: list[object],
    actor: str,
    audit_action: str,
    resource_id: str,
    request_payload: JsonObject | None = None,
    audit_detail: JsonObject | None = None,
    batch_id: str | None = None,
) -> TaskRetryBase:
    return TaskRetryBase(
        task_name=task_name,
        task_type=task_type,
        celery_task=celery_task,
        celery_args=celery_args,
        actor=actor,
        audit_action=audit_action,
        resource_id=resource_id,
        batch_id=batch_id,
        request_payload=request_payload,
        audit_detail=audit_detail,
    )


def submit_analysis_task(
    session: Session,
    context: TaskSubmissionBase,
) -> TaskSubmitResponse:
    stored_task = create_analysis_task(
        session=session,
        task_name=context.task_name,
        status="PENDING",
        task_type=context.task_type,
        batch_id=context.batch_id,
        request_payload=context.request_payload,
    )
    delay_fn = getattr(context.celery_task, "delay", context.celery_task)
    async_result = delay_fn(stored_task.id, *context.celery_args)
    stored_task.celery_task_id = async_result.id
    session.add(stored_task)
    log_audit_event(
        session,
        actor=context.actor,
        action=context.audit_action,
        resource_type=context.resource_type,
        resource_id=context.resource_id or stored_task.id,
        detail=context.audit_detail,
    )
    session.commit()
    return TaskSubmitResponse(task_id=stored_task.id, status="PENDING", batch_id=context.batch_id)
