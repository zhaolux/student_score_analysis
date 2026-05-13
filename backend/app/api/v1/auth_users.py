from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from backend.app.api.v1.common import resolve_request_context
from backend.app.core.database import get_db_session
from backend.app.core.security import (
    change_user_password,
    create_user,
    list_users,
    require_admin,
    require_current_user,
    revoke_user_session,
    reset_user_password,
    list_user_sessions,
)
from backend.app.schemas.auth import (
    ChangePasswordRequest,
    CreateUserRequest,
    ResetPasswordRequest,
    SessionListItem,
    UserInfo,
    UserListItem,
)
from backend.app.schemas.common import MessageResponse
from backend.app.services.auth_flow_service import (
    build_user_create_audit_detail,
    build_session_list_items,
    build_user_list_items,
    build_user_session_revoke_detail,
    log_auth_audit_event,
)

router = APIRouter()


@router.get("/users/{username}/sessions")
def user_sessions(
    username: str,
    _: UserInfo = Depends(require_admin),
) -> list[SessionListItem]:
    return build_session_list_items(list_user_sessions(username))


@router.post("/users/{username}/sessions/{session_id}/revoke")
def revoke_user_session_api(
    username: str,
    session_id: str,
    request: Request,
    admin: UserInfo = Depends(require_admin),
    session: Session = Depends(get_db_session),
) -> MessageResponse:
    if not revoke_user_session(username, session_id):
        raise HTTPException(status_code=404, detail="会话不存在")

    request_context = resolve_request_context(request)
    log_auth_audit_event(
        session,
        actor=admin.username,
        action="revoke_user_session",
        resource_type="user_session",
        resource_id=f"{username}:{session_id}",
        detail=build_user_session_revoke_detail(request_context["ip_address"]),
    )
    return MessageResponse(message="会话已踢出")


@router.get("/users")
def users(_: UserInfo = Depends(require_admin)) -> list[UserListItem]:
    return build_user_list_items(list_users())


@router.post("/users")
def create_user_api(
    payload: CreateUserRequest,
    admin: UserInfo = Depends(require_admin),
    session: Session = Depends(get_db_session),
) -> UserInfo:
    try:
        user = create_user(
            username=payload.username,
            password=payload.password,
            name=payload.name,
            email=payload.email,
            role=payload.role,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    log_auth_audit_event(
        session,
        actor=admin.username,
        action="create_user",
        resource_type="user",
        resource_id=payload.username,
        detail=build_user_create_audit_detail(payload.role, payload.email),
    )
    return user


@router.post("/users/{username}/reset-password")
def reset_password_api(
    username: str,
    payload: ResetPasswordRequest,
    admin: UserInfo = Depends(require_admin),
    session: Session = Depends(get_db_session),
) -> MessageResponse:
    try:
        reset_user_password(username, payload.new_password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    log_auth_audit_event(
        session,
        actor=admin.username,
        action="reset_password",
        resource_type="user",
        resource_id=username,
    )
    return MessageResponse(message="密码已重置")


@router.post("/me/change-password")
def change_password_api(
    payload: ChangePasswordRequest,
    user: UserInfo = Depends(require_current_user),
    session: Session = Depends(get_db_session),
) -> MessageResponse:
    try:
        change_user_password(user.username, payload.current_password, payload.new_password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    log_auth_audit_event(
        session,
        actor=user.username,
        action="change_password",
        resource_type="user",
        resource_id=user.username,
    )
    return MessageResponse(message="密码已修改")
