from __future__ import annotations

from backend.app.core.database import SessionLocal
from backend.app.repositories.task_repository import update_analysis_task
from backend.app.schemas.score import ScoreItem
from backend.app.services.report_service import (
    export_multi_exam_batch_report,
    export_multi_exam_trend_report,
    export_single_exam_report,
)
from backend.app.services.score_service import analyze_score_records
from backend.app.tasks.celery_app import celery_app


@celery_app.task(name="score_analysis.analyze")
def analyze_scores_task(task_id: str, batch_name: str, records: list[dict]) -> dict:
    items = [ScoreItem.model_validate(item) for item in records]
    session = SessionLocal()

    try:
        result = analyze_score_records(
            items,
            batch_name=batch_name,
            session=session,
            source_type="api_async",
        ).model_dump()
        update_analysis_task(
            session,
            task_id,
            status="SUCCESS",
            result_payload=result,
            exam_batch_id=result.get("batch_id"),
        )
        session.commit()
        return result
    except Exception as exc:
        update_analysis_task(
            session,
            task_id,
            status="FAILURE",
            error_message=str(exc),
        )
        session.commit()
        raise
    finally:
        session.close()


@celery_app.task(name="score_analysis.export_single_report")
def export_single_report_task(task_id: str, batch_id: str) -> dict:
    session = SessionLocal()
    try:
        file_path = export_single_exam_report(session, batch_id)
        result = {"file_path": file_path, "batch_id": batch_id}
        update_analysis_task(
            session,
            task_id,
            status="SUCCESS",
            result_payload=result,
            exam_batch_id=batch_id,
        )
        session.commit()
        return result
    except Exception as exc:
        update_analysis_task(session, task_id, status="FAILURE", error_message=str(exc))
        session.commit()
        raise
    finally:
        session.close()


@celery_app.task(name="score_analysis.export_multi_report")
def export_multi_report_task(task_id: str, report_name: str, records: list[dict]) -> dict:
    session = SessionLocal()
    try:
        file_path = export_multi_exam_trend_report(records, report_name)
        result = {"file_path": file_path}
        update_analysis_task(session, task_id, status="SUCCESS", result_payload=result)
        session.commit()
        return result
    except Exception as exc:
        update_analysis_task(session, task_id, status="FAILURE", error_message=str(exc))
        session.commit()
        raise
    finally:
        session.close()


@celery_app.task(name="score_analysis.export_multi_batch_report")
def export_multi_batch_report_task(task_id: str, batch_id: str) -> dict:
    session = SessionLocal()
    try:
        file_path = export_multi_exam_batch_report(session, batch_id)
        result = {"file_path": file_path, "batch_id": batch_id}
        update_analysis_task(session, task_id, status="SUCCESS", result_payload=result)
        session.commit()
        return result
    except Exception as exc:
        update_analysis_task(session, task_id, status="FAILURE", error_message=str(exc))
        session.commit()
        raise
    finally:
        session.close()
