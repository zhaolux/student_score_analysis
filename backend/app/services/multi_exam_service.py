from __future__ import annotations

from sqlalchemy.orm import Session

from backend.app.core.types import JsonObject
from backend.app.schemas.score import MultiExamScoreItem
from backend.app.schemas.trend import MultiExamAnalyzeResponse
from backend.app.services.analysis_pipeline_service import build_analysis_dataframe, persist_multi_exam_analysis
from backend.app.services.risk_rules import identify_risk_students
from backend.app.services.trend_math import (
    class_trend,
    prepare_multi_exam_data,
    progress_analysis,
    student_trend,
    subject_trend,
)

MultiExamOverview = JsonObject
MultiExamAnalysisPayload = JsonObject


def analyze_multi_exam_records(
    records: list[MultiExamScoreItem],
    *,
    batch_name: str = "多次考试趋势分析",
    session: Session | None = None,
    source_type: str = "manual",
) -> MultiExamAnalyzeResponse:
    df = build_analysis_dataframe(records)
    prepared_df = prepare_multi_exam_data(df)

    subject_trend_df = subject_trend(prepared_df)
    class_trend_df = class_trend(prepared_df)
    student_trend_df = student_trend(prepared_df)
    improved_df, declined_df = progress_analysis(prepared_df)
    risk_students = identify_risk_students(prepared_df)

    overview: MultiExamOverview = {
        "学生人数": prepared_df["姓名"].nunique(),
        "班级数量": prepared_df["班级"].nunique(),
        "考试次数": prepared_df["考试名称"].nunique(),
        "数据记录数": len(prepared_df),
    }

    batch_id: str | None = None
    if session is not None:
        batch_id = persist_multi_exam_analysis(
            session,
            batch_name=batch_name,
            source_type=source_type,
            records=records,
            analyzed_rows=prepared_df.to_dict(orient="records"),
        )

    payload: MultiExamAnalysisPayload = {
        "batch_id": batch_id,
        "overview": overview,
        "subject_trend": subject_trend_df.to_dict(orient="records"),
        "class_trend": class_trend_df.to_dict(orient="records"),
        "student_trend": student_trend_df.to_dict(orient="records"),
        "improved_students": improved_df.to_dict(orient="records"),
        "declined_students": declined_df.to_dict(orient="records"),
        "risk_students": risk_students,
    }
    return MultiExamAnalyzeResponse(
        **payload,
    )
