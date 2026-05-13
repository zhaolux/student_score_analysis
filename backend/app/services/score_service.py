from __future__ import annotations

import hashlib
import json

import pandas as pd
from sqlalchemy.orm import Session

from backend.app.core.cache import get_cache_json, set_cache_json
from backend.app.core.types import JsonObject
from backend.app.schemas.analysis import AnalyzeScoresResponse
from backend.app.schemas.score import ScoreItem
from backend.app.services.analysis_pipeline_service import build_analysis_dataframe, persist_single_exam_analysis
from backend.app.services.score_math import analyze_scores

ScoreAnalysisPayload = JsonObject


def _build_cache_key(records: list[ScoreItem]) -> str:
    payload = [record.to_analysis_dict() for record in records]
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return f"score-analysis:{hashlib.sha256(raw.encode('utf-8')).hexdigest()}"


def _build_score_analysis_payload(
    *,
    batch_id: str | None,
    summary: dict[str, object],
    class_summary: pd.DataFrame,
    weak_students: pd.DataFrame,
) -> ScoreAnalysisPayload:
    return {
        "batch_id": batch_id,
        "summary": summary,
        "class_summary": class_summary.to_dict(orient="records"),
        "weak_students": weak_students.to_dict(orient="records"),
        "cache_hit": False,
    }


def analyze_score_records(
    records: list[ScoreItem],
    *,
    batch_name: str = "未命名考试",
    session: Session | None = None,
    source_type: str = "manual",
) -> AnalyzeScoresResponse:
    cache_key = _build_cache_key(records)
    if session is None:
        cached = get_cache_json(cache_key)
        if cached:
            return AnalyzeScoresResponse(**cached, cache_hit=True)

    df = build_analysis_dataframe(records)
    result_df, summary, class_summary, weak_students = analyze_scores(df)

    batch_id: str | None = None
    if session is not None:
        batch_id = persist_single_exam_analysis(
            session,
            batch_name=batch_name,
            source_type=source_type,
            records=records,
            analyzed_rows=result_df.to_dict(orient="records"),
        )

    result: ScoreAnalysisPayload = _build_score_analysis_payload(
        batch_id=batch_id,
        summary=summary,
        class_summary=class_summary,
        weak_students=weak_students,
    )
    set_cache_json(cache_key, {**result, "batch_id": None, "cache_hit": False})

    return AnalyzeScoresResponse(**result)
