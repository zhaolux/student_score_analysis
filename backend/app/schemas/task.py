from __future__ import annotations

from pydantic import BaseModel

from backend.app.core.types import JsonObject


class TaskIdentity(BaseModel):
    task_id: str
    status: str
    batch_id: str | None = None


class TaskSubmitResponse(TaskIdentity):
    pass


class TaskStatusData(BaseModel):
    task_type: str | None = None
    result_path: str | None = None
    result: JsonObject | None = None


class TaskStatusResponse(TaskIdentity, TaskStatusData):
    pass


class TaskListData(BaseModel):
    task_name: str
    task_type: str
    status: str
    batch_id: str | None = None
    result_path: str | None = None
    error_message: str | None = None
    created_at: str
    updated_at: str


class TaskListItem(TaskIdentity, TaskListData):
    pass
