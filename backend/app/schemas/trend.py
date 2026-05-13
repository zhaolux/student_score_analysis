from __future__ import annotations

from pydantic import BaseModel

from backend.app.core.types import JsonObject


class TrendAnalysisData(BaseModel):
    overview: JsonObject
    subject_trend: list[JsonObject]
    class_trend: list[JsonObject]
    student_trend: list[JsonObject]
    improved_students: list[JsonObject]
    declined_students: list[JsonObject]
    risk_students: list[JsonObject]


class MultiExamAnalyzeResponse(TrendAnalysisData):
    batch_id: str | None = None
