from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models.exam import ExamBatch, StudentScore
from backend.app.repositories.response_mapper import build_exam_batch_detail_response, build_exam_batch_list_items
from backend.app.schemas.score import ScoreItem


def create_exam_batch(
    session: Session,
    batch_name: str,
    source_type: str,
    records: list[ScoreItem],
) -> ExamBatch:
    exam_batch = ExamBatch(
        batch_name=batch_name,
        source_type=source_type,
        student_count=len(records),
    )
    session.add(exam_batch)
    session.flush()
    return exam_batch


def save_student_scores(
    session: Session,
    exam_batch_id: str,
    analyzed_rows: list[dict[str, object]],
) -> None:
    for row in analyzed_rows:
        risk_flags = []
        if row["语文"] < 60:
            risk_flags.append("chinese_failed")
        if row["数学"] < 60:
            risk_flags.append("math_failed")
        if row["英语"] < 60:
            risk_flags.append("english_failed")

        session.add(
            StudentScore(
                exam_batch_id=exam_batch_id,
                student_name=row["姓名"],
                class_name=row["班级"],
                chinese=row["语文"],
                math=row["数学"],
                english=row["英语"],
                total_score=row["总分"],
                average_score=row["平均分"],
                class_rank=row["班级排名"],
                grade_rank=row["年级排名"],
                risk_flags=",".join(risk_flags) if risk_flags else None,
            )
        )


def list_exam_batches(session: Session, limit: int = 20):
    stmt = select(ExamBatch).order_by(ExamBatch.created_at.desc()).limit(limit)
    batches = session.scalars(stmt).all()
    return build_exam_batch_list_items(batches)


def get_exam_batch_detail(session: Session, batch_id: str):
    stmt = (
        select(ExamBatch)
        .options(selectinload(ExamBatch.scores))
        .where(ExamBatch.id == batch_id)
    )
    batch = session.scalars(stmt).first()
    if batch is None:
        return None
    return build_exam_batch_detail_response(batch)


def delete_exam_batch(session: Session, batch_id: str) -> bool:
    batch = session.get(ExamBatch, batch_id)
    if batch is None:
        return False

    session.delete(batch)
    session.commit()
    return True
