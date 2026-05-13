from __future__ import annotations

from pydantic import BaseModel


class AuditLogData(BaseModel):
    id: int
    actor: str
    action: str
    resource_type: str
    resource_id: str | None = None
    detail: str | None = None
    created_at: str


class AuditLogItem(AuditLogData):
    pass
