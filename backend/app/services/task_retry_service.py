from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from backend.app.models.task import AnalysisTask
from backend.app.services.task_contexts import CeleryTaskLike
from backend.app.services.task_service import build_retry_task_submission_context, submit_analysis_task
from backend.app.services.task_state_service import load_task_payload
from backend.app.schemas.task import TaskSubmitResponse
from backend.app.tasks.analysis_tasks import (
    analyze_scores_task,
    export_multi_batch_report_task,
    export_multi_report_task,
    export_single_report_task,
)


def _require_str_field(payload: dict[str, object], field: str, error_message: str) -> str:
    value = payload.get(field)
    if not isinstance(value, str) or not value.strip():
        raise HTTPException(status_code=400, detail=error_message)
    return value


def retry_analysis_task(
    session: Session,
    task: AnalysisTask,
    *,
    actor: str,
) -> TaskSubmitResponse:
    if task.status in {"PENDING", "STARTED"}:
        raise HTTPException(status_code=400, detail="任务尚未结束，无法重试")

    payload = load_task_payload(task.request_payload)
    if not payload:
        raise HTTPException(status_code=400, detail="任务缺少请求参数，无法重试")

    task_name = f"{task.task_name}（重试）"
    task_type = task.task_type

    if task_type == "score_analysis":
        records = payload.get("records")
        batch_name = payload.get("batch_name", "未命名考试")
        if not isinstance(records, list):
            raise HTTPException(status_code=400, detail="任务参数缺失，无法重试")
        context = build_retry_task_submission_context(
            resource_id=task.id,
            actor=actor,
            task_name=task_name,
            task_type=task_type,
            celery_task=analyze_scores_task,
            celery_args=[batch_name, records],
            audit_action="retry_score_analysis",
            audit_detail={"retry_of": task.id, "task_type": task_type},
            batch_id=task.exam_batch_id,
        )
        return submit_analysis_task(session, context)

    if task_type == "single_report_export":
        batch_id = _require_str_field(payload, "batch_id", "任务参数缺失，无法重试")
        context = build_retry_task_submission_context(
            resource_id=task.id,
            actor=actor,
            task_name=task_name,
            task_type=task_type,
            celery_task=export_single_report_task,
            celery_args=[batch_id],
            audit_action="retry_single_report_export",
            audit_detail={"retry_of": task.id, "batch_id": batch_id},
            batch_id=batch_id,
        )
        return submit_analysis_task(session, context)

    if task_type == "multi_report_export":
        report_name = payload.get("report_name", "多次考试趋势")
        records = payload.get("records")
        if not isinstance(records, list):
            raise HTTPException(status_code=400, detail="任务参数缺失，无法重试")
        context = build_retry_task_submission_context(
            resource_id=task.id,
            actor=actor,
            task_name=task_name,
            task_type=task_type,
            celery_task=export_multi_report_task,
            celery_args=[report_name, records],
            audit_action="retry_multi_report_export",
            audit_detail={"retry_of": task.id, "report_name": report_name},
        )
        return submit_analysis_task(session, context)

    if task_type == "multi_batch_report_export":
        batch_id = _require_str_field(payload, "batch_id", "任务参数缺失，无法重试")
        context = build_retry_task_submission_context(
            resource_id=task.id,
            actor=actor,
            task_name=task_name,
            task_type=task_type,
            celery_task=export_multi_batch_report_task,
            celery_args=[batch_id],
            audit_action="retry_multi_batch_report_export",
            audit_detail={"retry_of": task.id, "batch_id": batch_id},
            batch_id=batch_id,
        )
        return submit_analysis_task(session, context)

    raise HTTPException(status_code=400, detail="不支持重试该任务类型")
