from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db_session
from backend.app.core.security import require_admin, require_teacher_or_admin
from backend.app.repositories.task_repository import get_analysis_task, list_analysis_tasks
from backend.app.schemas.auth import UserInfo
from backend.app.schemas.common import SimpleActionResponse
from backend.app.schemas.task import TaskListItem, TaskStatusResponse
from backend.app.services.task_retry_service import retry_analysis_task
from backend.app.services.task_state_service import build_task_status_response

router = APIRouter()


@router.get("/tasks")
def get_tasks(
    limit: int = 20,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_teacher_or_admin),
) -> list[TaskListItem]:
    return list_analysis_tasks(session, limit=limit)


@router.get("/tasks/{task_id}")
def get_task_status(
    task_id: str,
    session: Session = Depends(get_db_session),
    _: UserInfo = Depends(require_teacher_or_admin),
) -> TaskStatusResponse:
    task = get_analysis_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")

    return build_task_status_response(task)


@router.post("/tasks/{task_id}/retry")
def retry_task(
    task_id: str,
    admin: UserInfo = Depends(require_admin),
    session: Session = Depends(get_db_session),
) -> SimpleActionResponse:
    task = get_analysis_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    new_task = retry_analysis_task(session, task, actor=admin.username)

    return SimpleActionResponse(success=True, message="任务已重新提交", task_id=new_task.task_id)
