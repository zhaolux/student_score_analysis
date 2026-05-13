from __future__ import annotations

from pydantic import BaseModel


class MessageResponse(BaseModel):
    message: str


class SimpleActionResponse(MessageResponse):
    success: bool
    task_id: str | None = None
