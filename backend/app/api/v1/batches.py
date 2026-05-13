from __future__ import annotations

from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db_session
from backend.app.core.security import require_admin, require_teacher_or_admin
from backend.app.repositories.multi_exam_repository import (
    delete_multi_exam_batch,
    get_multi_exam_batch_detail,
    list_multi_exam_batches,
)
from backend.app.repositories.student_repository import (
    delete_exam_batch,
    get_exam_batch_detail,
    list_exam_batches,
)
from backend.app.schemas.auth import UserInfo
from backend.app.schemas.batch import BatchDetailResponse, BatchListItem, MultiExamBatchDetailResponse, MultiExamBatchListItem
from backend.app.schemas.common import SimpleActionResponse
from backend.app.schemas.task import TaskSubmitResponse
from backend.app.services.audit_service import log_audit_event
from backend.app.services.task_service import build_export_task_submission_context, submit_analysis_task
from backend.app.tasks.analysis_tasks import export_multi_batch_report_task

router = APIRouter()


def _delete_batch_and_log(
    *,
    session: Session,
    admin: UserInfo,
    batch_id: str,
    delete_fn: Callable[[Session, str], bool],
    action: str,
    resource_type: str,
    not_found_message: str,
    success_message: str,
) -> SimpleActionResponse:
    if not delete_fn(session, batch_id):
        raise HTTPException(status_code=404, detail=not_found_message)

    log_audit_event(
        session,
        actor=admin.username,
        action=action,
        resource_type=resource_type,
        resource_id=batch_id,
        detail={"batch_id": batch_id},
    )
    session.commit()
    return SimpleActionResponse(success=True, message=success_message)


@router.get("/batches")
def get_batches(
    limit: int = 20,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_teacher_or_admin),
) -> list[BatchListItem]:
    return list_exam_batches(session, limit=limit)


@router.get("/batches/{batch_id}")
def get_batch_detail(
    batch_id: str,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_teacher_or_admin),
) -> BatchDetailResponse:
    batch = get_exam_batch_detail(session, batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="批次不存在")
    return batch


@router.delete("/batches/{batch_id}")
def remove_batch(
    batch_id: str,
    admin: UserInfo = Depends(require_admin),
    session: Session = Depends(get_db_session),
) -> SimpleActionResponse:
    return _delete_batch_and_log(
        session=session,
        admin=admin,
        batch_id=batch_id,
        delete_fn=delete_exam_batch,
        action="delete_exam_batch",
        resource_type="exam_batch",
        not_found_message="批次不存在",
        success_message="批次已删除",
    )


@router.get("/trends/batches")
def get_multi_exam_batches_api(
    limit: int = 20,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_teacher_or_admin),
) -> list[MultiExamBatchListItem]:
    return list_multi_exam_batches(session, limit=limit)


@router.get("/trends/batches/{batch_id}")
def get_multi_exam_batch_detail_api(
    batch_id: str,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_teacher_or_admin),
) -> MultiExamBatchDetailResponse:
    batch = get_multi_exam_batch_detail(session, batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="趋势批次不存在")
    return batch


@router.delete("/trends/batches/{batch_id}")
def remove_multi_exam_batch(
    batch_id: str,
    admin: UserInfo = Depends(require_admin),
    session: Session = Depends(get_db_session),
) -> SimpleActionResponse:
    return _delete_batch_and_log(
        session=session,
        admin=admin,
        batch_id=batch_id,
        delete_fn=delete_multi_exam_batch,
        action="delete_multi_exam_batch",
        resource_type="multi_exam_batch",
        not_found_message="趋势批次不存在",
        success_message="趋势批次已删除",
    )


@router.post("/trends/batches/{batch_id}/export")
def export_multi_exam_batch(
    batch_id: str,
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_admin),
) -> TaskSubmitResponse:
    context = build_export_task_submission_context(
        task_name=f"趋势批次报告导出-{batch_id[:8]}",
        task_type="multi_batch_report_export",
        celery_task=export_multi_batch_report_task,
        celery_args=[batch_id],
        actor=user.username,
        audit_action="export_multi_batch_report",
        batch_id=batch_id,
        request_payload={"batch_id": batch_id},
        audit_detail={"batch_id": batch_id},
    )
    return submit_analysis_task(session, context)
