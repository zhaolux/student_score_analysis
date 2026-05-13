from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.api.v1.common import resolve_report_file
from backend.app.core.database import get_db_session
from backend.app.core.security import require_admin, require_current_user
from backend.app.schemas.analysis import MultiExamAnalyzeRequest
from backend.app.schemas.auth import UserInfo
from backend.app.schemas.task import TaskSubmitResponse
from backend.app.services.task_service import build_export_task_submission_context, submit_analysis_task
from backend.app.tasks.analysis_tasks import (
    export_multi_report_task,
    export_single_report_task,
)

router = APIRouter()


@router.post("/batches/{batch_id}/export")
def export_batch_report(
    batch_id: str,
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_admin),
) -> TaskSubmitResponse:
    context = build_export_task_submission_context(
        task_name=f"批次报告导出-{batch_id[:8]}",
        task_type="single_report_export",
        celery_task=export_single_report_task,
        celery_args=[batch_id],
        actor=user.username,
        audit_action="export_single_report",
        batch_id=batch_id,
        request_payload={"batch_id": batch_id},
        audit_detail={"batch_id": batch_id},
    )
    return submit_analysis_task(session, context)


@router.post("/trends/export")
def export_multi_exam_report(
    payload: MultiExamAnalyzeRequest,
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_admin),
) -> TaskSubmitResponse:
    records = [record.model_dump(by_alias=True) for record in payload.records]
    context = build_export_task_submission_context(
        task_name="趋势分析报告导出",
        task_type="multi_report_export",
        celery_task=export_multi_report_task,
        celery_args=["多次考试趋势", records],
        actor=user.username,
        audit_action="export_multi_report",
        request_payload={
            "report_name": "多次考试趋势",
            "records": records,
        },
        audit_detail={"record_count": len(payload.records)},
    )
    return submit_analysis_task(session, context)


@router.get("/download")
def download_report(
    path: str,
    _: UserInfo = Depends(require_current_user),
) -> FileResponse:
    target = resolve_report_file(path)
    return FileResponse(target, filename=target.name)
