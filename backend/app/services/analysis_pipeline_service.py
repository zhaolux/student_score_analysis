from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

import pandas as pd
from sqlalchemy.orm import Session

from backend.app.core.types import JsonObject
from backend.app.repositories.multi_exam_repository import create_multi_exam_batch, save_multi_exam_scores
from backend.app.repositories.student_repository import create_exam_batch, save_student_scores


AnalysisRow = JsonObject


class AnalysisRecordLike(Protocol):
    def to_analysis_dict(self) -> AnalysisRow: ...


class BatchLike(Protocol):
    id: str


class BatchCreator(Protocol):
    def __call__(
        self,
        *,
        session: Session,
        batch_name: str,
        source_type: str,
        records: Sequence[AnalysisRecordLike],
    ) -> BatchLike: ...


class ScoreSaver(Protocol):
    def __call__(
        self,
        *,
        session: Session,
        analyzed_rows: Sequence[AnalysisRow],
        **kwargs: object,
    ) -> None: ...


AnalysisBatchPayload = JsonObject


def build_analysis_dataframe(records: Sequence[AnalysisRecordLike]) -> pd.DataFrame:
    return pd.DataFrame([record.to_analysis_dict() for record in records])


def _persist_analysis_batch(
    session: Session,
    *,
    batch_name: str,
    source_type: str,
    records: Sequence[AnalysisRecordLike],
    analyzed_rows: Sequence[AnalysisRow],
    create_batch: BatchCreator,
    save_scores: ScoreSaver,
    batch_id_kw: str,
) -> str:
    batch = create_batch(
        session=session,
        batch_name=batch_name,
        source_type=source_type,
        records=records,
    )
    save_scores(
        session=session,
        **{batch_id_kw: batch.id},
        analyzed_rows=analyzed_rows,
    )
    session.commit()
    return batch.id


def persist_single_exam_analysis(
    session: Session,
    *,
    batch_name: str,
    source_type: str,
    records: Sequence[AnalysisRecordLike],
    analyzed_rows: Sequence[AnalysisRow],
) -> str:
    return _persist_analysis_batch(
        session,
        batch_name=batch_name,
        source_type=source_type,
        records=records,
        analyzed_rows=analyzed_rows,
        create_batch=create_exam_batch,
        save_scores=save_student_scores,
        batch_id_kw="exam_batch_id",
    )


def persist_multi_exam_analysis(
    session: Session,
    *,
    batch_name: str,
    source_type: str,
    records: Sequence[AnalysisRecordLike],
    analyzed_rows: Sequence[AnalysisRow],
) -> str:
    return _persist_analysis_batch(
        session,
        batch_name=batch_name,
        source_type=source_type,
        records=records,
        analyzed_rows=analyzed_rows,
        create_batch=create_multi_exam_batch,
        save_scores=save_multi_exam_scores,
        batch_id_kw="batch_id",
    )
