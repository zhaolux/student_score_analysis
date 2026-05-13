from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from backend.app.core.database import get_db_session
from backend.app.core.security import require_teacher_or_admin
from backend.app.schemas.auth import UserInfo
from backend.app.schemas.analysis import (
    AnalyzeScoresRequest,
    AnalyzeScoresResponse,
    MultiExamAnalyzeRequest,
    UploadAnalysisResponse,
)
from backend.app.schemas.task import TaskSubmitResponse
from backend.app.schemas.trend import MultiExamAnalyzeResponse
from backend.app.services.analysis_flow_service import (
    build_async_upload_request_payload,
    build_score_analysis_audit_detail,
    dump_records,
    log_analysis_audit_event,
)
from backend.app.services.multi_exam_service import analyze_multi_exam_records
from backend.app.services.score_service import analyze_score_records
from backend.app.services.task_contexts import TaskSubmissionBase
from backend.app.services.task_service import build_task_submission_context, submit_analysis_task
from backend.app.services.upload_service import parse_multi_exam_excel, parse_score_excel
from backend.app.tasks.analysis_tasks import analyze_scores_task

router = APIRouter()


def _build_score_analysis_submission_context(
    *,
    batch_name: str,
    records: list[dict[str, object]],
    actor: str,
    audit_action: str,
    request_payload: dict[str, object],
    audit_detail: dict[str, object],
) -> TaskSubmissionBase:
    context = build_task_submission_context(
        task_name=f"{batch_name}-异步分析" if audit_action == "submit_async_analysis" else f"{batch_name}-上传异步分析",
        task_type="score_analysis",
        celery_task=analyze_scores_task,
        celery_args=[batch_name, records],
        actor=actor,
        audit_action=audit_action,
        request_payload=request_payload,
        audit_detail=audit_detail,
    )
    return context


def _log_score_analysis_audit(
    *,
    session: Session,
    actor: str,
    action: str,
    resource_type: str,
    resource_id: str,
    batch_name: str,
    record_count: int,
    filename: str | None = None,
) -> None:
    log_analysis_audit_event(
        session,
        actor=actor,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        detail=build_score_analysis_audit_detail(
            batch_name=batch_name,
            record_count=record_count,
            filename=filename,
        ),
    )


def _build_upload_analysis_response(
    *,
    filename: str | None,
    record_count: int,
    task: TaskSubmitResponse | None = None,
    analysis: AnalyzeScoresResponse | None = None,
) -> UploadAnalysisResponse:
    return UploadAnalysisResponse(
        filename=filename or "upload.xlsx",
        record_count=record_count,
        task=task,
        analysis=analysis,
    )


@router.post("/analyze")
def analyze_scores(
    payload: AnalyzeScoresRequest,
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_teacher_or_admin),
) -> AnalyzeScoresResponse:
    result = analyze_score_records(
        payload.records,
        batch_name=payload.batch_name,
        session=session,
        source_type="api_sync",
    )
    if result.batch_id:
        _log_score_analysis_audit(
            session=session,
            actor=user.username,
            action="analyze_scores",
            resource_type="exam_batch",
            resource_id=result.batch_id,
            batch_name=payload.batch_name,
            record_count=len(payload.records),
        )
    return result


@router.post("/analyze/async")
def analyze_scores_async(
    payload: AnalyzeScoresRequest,
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_teacher_or_admin),
) -> TaskSubmitResponse:
    records = dump_records(payload.records)
    context = _build_score_analysis_submission_context(
        batch_name=payload.batch_name,
        records=records,
        actor=user.username,
        audit_action="submit_async_analysis",
        request_payload=payload.model_dump(by_alias=True),
        audit_detail=build_score_analysis_audit_detail(
            batch_name=payload.batch_name,
            record_count=len(payload.records),
        ),
    )
    return submit_analysis_task(session, context)


@router.post("/analyze/upload")
def analyze_scores_by_upload(
    file: UploadFile = File(...),
    batch_name: str = Form(default="未命名考试"),
    async_mode: bool = Form(default=False),
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_teacher_or_admin),
) -> UploadAnalysisResponse:
    records = parse_score_excel(file)
    if async_mode:
        dumped_records = dump_records(records)
        context = _build_score_analysis_submission_context(
            batch_name=batch_name,
            records=dumped_records,
            actor=user.username,
            audit_action="submit_async_upload_analysis",
            request_payload=build_async_upload_request_payload(
                batch_name=batch_name,
                filename=file.filename,
                records=dumped_records,
            ),
            audit_detail=build_score_analysis_audit_detail(
                batch_name=batch_name,
                record_count=len(records),
                filename=file.filename,
            ),
        )
        task = submit_analysis_task(session, context)
        return UploadAnalysisResponse(
            filename=file.filename or "upload.xlsx",
            record_count=len(records),
            task=task,
            analysis=None,
        )

    analysis = analyze_score_records(
        records,
        batch_name=batch_name,
        session=session,
        source_type="api_upload",
    )
    if analysis.batch_id:
        _log_score_analysis_audit(
            session=session,
            actor=user.username,
            action="analyze_scores_upload",
            resource_type="exam_batch",
            resource_id=analysis.batch_id,
            batch_name=batch_name,
            record_count=len(records),
            filename=file.filename,
        )
    return _build_upload_analysis_response(filename=file.filename, record_count=len(records), analysis=analysis)


@router.post("/trends/analyze")
def analyze_multi_exam_scores(
    payload: MultiExamAnalyzeRequest,
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_teacher_or_admin),
) -> MultiExamAnalyzeResponse:
    result = analyze_multi_exam_records(
        payload.records,
        batch_name="多次考试趋势分析",
        session=session,
        source_type="api_sync",
    )
    if result.batch_id:
        _log_score_analysis_audit(
            session=session,
            actor=user.username,
            action="analyze_multi_exam",
            resource_type="multi_exam_batch",
            resource_id=result.batch_id,
            batch_name="多次考试趋势分析",
            record_count=len(payload.records),
        )
    return result


@router.post("/trends/upload")
def analyze_multi_exam_scores_by_upload(
    file: UploadFile = File(...),
    session: Session = Depends(get_db_session),
    user: UserInfo = Depends(require_teacher_or_admin),
) -> MultiExamAnalyzeResponse:
    records = parse_multi_exam_excel(file)
    result = analyze_multi_exam_records(
        records,
        batch_name=file.filename or "多次考试趋势分析",
        session=session,
        source_type="api_upload",
    )
    if result.batch_id:
        _log_score_analysis_audit(
            session=session,
            actor=user.username,
            action="analyze_multi_exam_upload",
            resource_type="multi_exam_batch",
            resource_id=result.batch_id,
            batch_name=file.filename or "多次考试趋势分析",
            record_count=len(records),
            filename=file.filename,
        )
    return result
