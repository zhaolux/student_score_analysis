from __future__ import annotations

from pydantic import BaseModel

from backend.app.schemas.trend import TrendAnalysisData


class BatchMetadata(BaseModel):
    id: str
    batch_name: str
    source_type: str
    student_count: int
    created_at: str


class BatchListItem(BatchMetadata):
    pass


class BatchScoreItem(BaseModel):
    id: int
    student_name: str
    class_name: str
    chinese: float
    math: float
    english: float
    total_score: float
    average_score: float
    class_rank: int
    grade_rank: int
    risk_flags: str | None = None


class BatchDetailResponse(BatchMetadata):
    scores: list[BatchScoreItem]


class MultiExamBatchMetadata(BatchMetadata):
    exam_count: int
    record_count: int


class MultiExamBatchListItem(MultiExamBatchMetadata):
    pass


class MultiExamBatchDetailResponse(MultiExamBatchMetadata, TrendAnalysisData):
    pass
