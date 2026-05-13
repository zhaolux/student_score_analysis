from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from io import StringIO
from pathlib import Path
from typing import Iterable

from fastapi import HTTPException, Request
from fastapi.responses import Response

from backend.app.core.types import JsonObject
from backend.app.models.audit import AuditLog
from backend.app.schemas.audit import AuditLogItem


@dataclass(frozen=True)
class AuditLogView:
    id: int
    actor: str
    action: str
    resource_type: str
    resource_id: str | None
    detail: str | None
    created_at: str


def parse_optional_datetime_range(
    date_from: str | None,
    date_to: str | None,
) -> tuple[datetime | None, datetime | None]:
    try:
        parsed_date_from = datetime.fromisoformat(date_from) if date_from else None
        parsed_date_to = datetime.fromisoformat(date_to) if date_to else None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="无效的时间格式，请使用 ISO 时间") from exc
    return parsed_date_from, parsed_date_to


def build_audit_log_views(logs: Iterable[AuditLog]) -> list[AuditLogView]:
    return [
        AuditLogView(
            id=log.id,
            actor=log.actor,
            action=log.action,
            resource_type=log.resource_type,
            resource_id=log.resource_id,
            detail=log.detail,
            created_at=log.created_at.isoformat(),
        )
        for log in logs
    ]


def serialize_audit_logs(logs: list[AuditLog]) -> list[AuditLogItem]:
    return [
        AuditLogItem(
            id=view.id,
            actor=view.actor,
            action=view.action,
            resource_type=view.resource_type,
            resource_id=view.resource_id,
            detail=view.detail,
            created_at=view.created_at,
        )
        for view in build_audit_log_views(logs)
    ]


def resolve_request_ip(request: Request) -> str | None:
    return resolve_request_context(request)["ip_address"]


def resolve_request_context(request: Request) -> JsonObject:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        ip_address = forwarded_for.split(",")[0].strip()
    elif request.client:
        ip_address = request.client.host
    else:
        ip_address = None
    return {
        "ip_address": ip_address,
        "user_agent": request.headers.get("user-agent"),
    }


def build_session_detail(
    *,
    session_id: str,
    device_id: str | None,
    device_name: str | None,
    ip_address: str | None,
    user_agent: str | None,
) -> JsonObject:
    return {
        "session_id": session_id,
        "device_id": device_id,
        "device_name": device_name,
        "ip_address": ip_address,
        "user_agent": user_agent,
    }


def build_audit_csv_response(logs: list[AuditLog]) -> Response:
    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["时间", "操作者", "动作", "资源类型", "资源ID", "明细"])
    for log in build_audit_log_views(logs):
        writer.writerow(
            [
                log.created_at,
                log.actor,
                log.action,
                log.resource_type,
                log.resource_id or "",
                log.detail or "",
            ]
        )

    filename = f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        content=buffer.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def resolve_report_file(path: str) -> Path:
    reports_root = Path("reports").resolve()
    target = Path(path).resolve()

    try:
        target.relative_to(reports_root)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid report path") from exc

    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Report not found")

    return target
