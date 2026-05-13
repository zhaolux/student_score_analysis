from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from backend.app.core.types import JsonObject


class TaskDelayResultLike(Protocol):
    id: str


class CeleryTaskLike(Protocol):
    def delay(self, *args: object) -> TaskDelayResultLike: ...

TaskArgs = list[object]


@dataclass(frozen=True)
class TaskSubmissionBase:
    task_name: str
    task_type: str
    celery_task: CeleryTaskLike
    celery_args: TaskArgs
    actor: str
    audit_action: str
    resource_type: str = "analysis_task"
    resource_id: str | None = None
    batch_id: str | None = None
    request_payload: JsonObject | None = None
    audit_detail: JsonObject | None = None

    def to_submit_kwargs(self) -> JsonObject:
        return {
            "task_name": self.task_name,
            "task_type": self.task_type,
            "celery_task": self.celery_task,
            "celery_args": self.celery_args,
            "actor": self.actor,
            "audit_action": self.audit_action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "batch_id": self.batch_id,
            "request_payload": self.request_payload,
            "audit_detail": self.audit_detail,
        }


@dataclass(frozen=True)
class TaskRetryBase(TaskSubmissionBase):
    resource_id: str = ""

    def to_submit_kwargs(self, *, actor: str, request_payload: JsonObject) -> JsonObject:
        payload = super().to_submit_kwargs()
        payload.update({"actor": actor, "resource_id": self.resource_id, "request_payload": request_payload})
        return payload
