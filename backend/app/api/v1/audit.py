from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.v1.common import build_audit_csv_response, parse_optional_datetime_range, serialize_audit_logs
from backend.app.core.database import get_db_session
from backend.app.core.security import require_admin
from backend.app.schemas.auth import UserInfo
from backend.app.schemas.audit import AuditLogItem
from backend.app.services.audit_service import AuditLogQuery, build_audit_log_query, list_audit_logs

router = APIRouter()


def _build_audit_query(
    *,
    limit: int,
    actor: str | None,
    action: str | None,
    resource_type: str | None,
    date_from: str | None,
    date_to: str | None,
) -> AuditLogQuery:
    parsed_date_from, parsed_date_to = parse_optional_datetime_range(date_from, date_to)
    return build_audit_log_query(
        limit=limit,
        actor=actor,
        action=action,
        resource_type=resource_type,
        date_from=parsed_date_from,
        date_to=parsed_date_to,
    )


def _list_audit_logs(
    *,
    session: Session,
    limit: int,
    actor: str | None,
    action: str | None,
    resource_type: str | None,
    date_from: str | None,
    date_to: str | None,
) -> list[AuditLogItem]:
    query = _build_audit_query(
        limit=limit,
        actor=actor,
        action=action,
        resource_type=resource_type,
        date_from=date_from,
        date_to=date_to,
    )
    logs = list_audit_logs(session, query)
    return serialize_audit_logs(logs)


@router.get("/audit")
def get_audit_trail(
    limit: int = 50,
    actor: str | None = None,
    action: str | None = None,
    resource_type: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_admin),
) -> list[AuditLogItem]:
    return _list_audit_logs(
        session=session,
        limit=limit,
        actor=actor,
        action=action,
        resource_type=resource_type,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/audit/export")
def export_audit_trail(
    limit: int = 200,
    actor: str | None = None,
    action: str | None = None,
    resource_type: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_admin),
):
    query = _build_audit_query(
        limit=limit,
        actor=actor,
        action=action,
        resource_type=resource_type,
        date_from=date_from,
        date_to=date_to,
    )
    logs = list_audit_logs(session, query)
    return build_audit_csv_response(logs)
