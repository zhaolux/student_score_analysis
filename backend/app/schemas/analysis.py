from __future__ import annotations

from pydantic import BaseModel, Field

from backend.app.core.types import JsonObject
from backend.app.schemas.score import MultiExamScoreItem, ScoreItem
from backend.app.schemas.task import TaskSubmitResponse


class AnalyzeScoresRequest(BaseModel):
    batch_name: str = Field(default="未命名考试", min_length=1, max_length=120)
    records: list[ScoreItem] = Field(min_length=1)


class SingleExamAnalysisData(BaseModel):
    summary: JsonObject
    class_summary: list[JsonObject]
    weak_students: list[JsonObject]


class AnalyzeScoresResponse(SingleExamAnalysisData):
    batch_id: str | None = None
    cache_hit: bool = False


class UploadAnalysisResponse(BaseModel):
    filename: str
    record_count: int
    task: TaskSubmitResponse | None = None
    analysis: AnalyzeScoresResponse | None = None


class MultiExamAnalyzeRequest(BaseModel):
    records: list[MultiExamScoreItem] = Field(min_length=1)
