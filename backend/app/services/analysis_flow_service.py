from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from sqlalchemy.orm import Session

from backend.app.core.types import JsonObject
from backend.app.services.audit_service import log_audit_event


class RecordDumpLike(Protocol):
    def model_dump(self, *, by_alias: bool = False) -> JsonObject: ...


def dump_records(records: Sequence[RecordDumpLike]) -> list[JsonObject]:
    return [record.model_dump(by_alias=True) for record in records]


def _build_count_detail(*, record_count: int, filename: str | None = None, **extra: object) -> JsonObject:
    detail = {**extra, "record_count": record_count}
    if filename is not None:
        detail["filename"] = filename
    return detail


def build_analysis_audit_detail(
    *,
    record_count: int,
    filename: str | None = None,
    batch_name: str | None = None,
) -> JsonObject:
    return _build_count_detail(record_count=record_count, filename=filename, batch_name=batch_name)


def build_score_analysis_audit_detail(
    *,
    batch_name: str,
    record_count: int,
    filename: str | None = None,
) -> JsonObject:
    return _build_count_detail(record_count=record_count, filename=filename, batch_name=batch_name)


def build_multi_exam_audit_detail(
    *,
    record_count: int,
    filename: str | None = None,
) -> JsonObject:
    return _build_count_detail(record_count=record_count, filename=filename)


def build_async_upload_request_payload(
    *,
    batch_name: str,
    filename: str | None,
    records: Sequence[JsonObject],
) -> JsonObject:
    return {
        "batch_name": batch_name,
        "async_mode": True,
        "filename": filename,
        "records": records,
    }


def log_analysis_audit_event(
    session: Session,
    *,
    actor: str,
    action: str,
    resource_type: str,
    resource_id: str,
    detail: JsonObject,
) -> None:
    log_audit_event(
        session,
        actor=actor,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        detail=detail,
    )
    session.commit()
