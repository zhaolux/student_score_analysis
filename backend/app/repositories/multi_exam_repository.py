from __future__ import annotations

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models.exam import MultiExamBatch, MultiExamScore
from backend.app.repositories.response_mapper import (
    build_multi_exam_batch_detail_response,
    build_multi_exam_batch_list_items,
)
from backend.app.schemas.score import MultiExamScoreItem
from backend.app.services.risk_rules import identify_risk_students
from backend.app.services.trend_math import class_trend, prepare_multi_exam_data, progress_analysis, student_trend, subject_trend


def create_multi_exam_batch(
    session: Session,
    batch_name: str,
    source_type: str,
    records: list[MultiExamScoreItem],
) -> MultiExamBatch:
    prepared_df = pd.DataFrame([record.to_analysis_dict() for record in records])
    batch = MultiExamBatch(
        batch_name=batch_name,
        source_type=source_type,
        student_count=int(prepared_df["姓名"].nunique()),
        exam_count=int(prepared_df["考试名称"].nunique()),
        record_count=len(prepared_df),
    )
    session.add(batch)
    session.flush()
    return batch


def save_multi_exam_scores(
    session: Session,
    batch_id: str,
    analyzed_rows: list[dict[str, object]],
) -> None:
    for row in analyzed_rows:
        session.add(
            MultiExamScore(
                batch_id=batch_id,
                exam_name=row["考试名称"],
                exam_date=pd.to_datetime(row["考试日期"]).to_pydatetime(),
                student_name=row["姓名"],
                class_name=row["班级"],
                chinese=row["语文"],
                math=row["数学"],
                english=row["英语"],
                total_score=row["总分"],
                average_score=row["平均分"],
            )
        )


def list_multi_exam_batches(session: Session, limit: int = 20):
    stmt = select(MultiExamBatch).order_by(MultiExamBatch.created_at.desc()).limit(limit)
    batches = session.scalars(stmt).all()
    return build_multi_exam_batch_list_items(batches)


def get_multi_exam_batch_detail(session: Session, batch_id: str):
    stmt = (
        select(MultiExamBatch)
        .options(selectinload(MultiExamBatch.scores))
        .where(MultiExamBatch.id == batch_id)
    )
    batch = session.scalars(stmt).first()
    if batch is None:
        return None

    df = pd.DataFrame(
        [
            {
                "考试名称": score.exam_name,
                "考试日期": score.exam_date,
                "姓名": score.student_name,
                "班级": score.class_name,
                "语文": score.chinese,
                "数学": score.math,
                "英语": score.english,
            }
            for score in batch.scores
        ]
    )
    prepared_df = prepare_multi_exam_data(df)
    subject_trend_df = subject_trend(prepared_df)
    class_trend_df = class_trend(prepared_df)
    student_trend_df = student_trend(prepared_df)
    improved_df, declined_df = progress_analysis(prepared_df)
    risk_students = identify_risk_students(prepared_df)
    return build_multi_exam_batch_detail_response(
        batch=batch,
        prepared_df=prepared_df,
        subject_trend_df=subject_trend_df,
        class_trend_df=class_trend_df,
        student_trend_df=student_trend_df,
        improved_df=improved_df,
        declined_df=declined_df,
        risk_students=risk_students,
    )


def delete_multi_exam_batch(session: Session, batch_id: str) -> bool:
    batch = session.get(MultiExamBatch, batch_id)
    if batch is None:
        return False

    session.delete(batch)
    session.commit()
    return True
