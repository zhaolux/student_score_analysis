from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.audit import AuditLog
from backend.app.core.json_utils import dump_json_object
from backend.app.core.types import JsonObject


@dataclass(frozen=True)
class AuditLogQuery:
    limit: int = 50
    actor: str | None = None
    action: str | None = None
    resource_type: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None


def log_audit_event(
    session: Session,
    *,
    actor: str,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    detail: JsonObject | None = None,
) -> None:
    session.add(
        AuditLog(
            actor=actor,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            detail=dump_json_object(detail),
        )
    )


def build_audit_log_query(
    *,
    limit: int = 50,
    actor: str | None = None,
    action: str | None = None,
    resource_type: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> AuditLogQuery:
    return AuditLogQuery(
        limit=limit,
        actor=actor,
        action=action,
        resource_type=resource_type,
        date_from=date_from,
        date_to=date_to,
    )


def list_audit_logs(
    session: Session,
    query: AuditLogQuery,
) -> list[AuditLog]:
    stmt = select(AuditLog)
    if query.actor:
        stmt = stmt.where(AuditLog.actor == query.actor)
    if query.action:
        stmt = stmt.where(AuditLog.action == query.action)
    if query.resource_type:
        stmt = stmt.where(AuditLog.resource_type == query.resource_type)
    if query.date_from is not None:
        stmt = stmt.where(AuditLog.created_at >= query.date_from)
    if query.date_to is not None:
        stmt = stmt.where(AuditLog.created_at <= query.date_to)

    stmt = stmt.order_by(AuditLog.created_at.desc()).limit(query.limit)
    return list(session.scalars(stmt).all())
