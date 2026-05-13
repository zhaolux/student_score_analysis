from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from backend.app.api.v1.common import resolve_request_context
from backend.app.core.database import get_db_session
from backend.app.core.security import (
    authenticate_user,
    get_refresh_session_info,
    issue_session_tokens,
    list_user_sessions,
    refresh_user_from_token,
    require_access_token_payload,
    require_current_user,
    revoke_refresh_token,
    revoke_token_payload,
)
from backend.app.schemas.auth import LoginRequest, LoginResponse, LogoutRequest, RefreshTokenRequest, SessionListItem, UserInfo
from backend.app.schemas.common import MessageResponse
from backend.app.services.auth_flow_service import (
    build_login_audit_detail,
    build_logout_audit_detail,
    build_refresh_audit_detail,
    build_session_list_items,
    log_auth_audit_event,
    resolve_session_context,
)

router = APIRouter()


def _build_request_session_context(
    request_context: dict[str, str | None],
    session_info: dict | None = None,
) -> dict[str, str | None]:
    return resolve_session_context(session_info, **request_context)


@router.post("/login")
def login(
    payload: LoginRequest,
    request: Request,
    session: Session = Depends(get_db_session),
    x_device_id: str | None = Header(default=None),
    x_device_name: str | None = Header(default=None),
) -> LoginResponse:
    request_context = resolve_request_context(request)
    user = authenticate_user(payload.username, payload.password)
    if user is None:
        session_context = _build_request_session_context(request_context)
        log_auth_audit_event(
            session,
            actor=payload.username,
            action="login_failed",
            resource_type="user",
            resource_id=payload.username,
            detail=build_login_audit_detail(
                session_id="",
                **session_context,
            ),
        )
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    session_context = _build_request_session_context(
        request_context,
        {"device_id": x_device_id, "device_name": x_device_name, **request_context},
    )
    access_token, access_expire, refresh_token, refresh_expire, session_id = issue_session_tokens(
        user,
        device_id=session_context["device_id"],
        device_name=session_context["device_name"],
        ip_address=session_context["ip_address"],
        user_agent=session_context["user_agent"],
    )
    log_auth_audit_event(
        session,
        actor=user.username,
        action="login_success",
        resource_type="user_session",
        resource_id=session_id,
        detail=build_login_audit_detail(
            session_id=session_id,
            **session_context,
        )
    )
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        access_expires_at=access_expire.isoformat(),
        refresh_expires_at=refresh_expire.isoformat(),
        user=user,
    )


@router.post("/refresh")
def refresh_token(
    payload: RefreshTokenRequest,
    request: Request,
    session: Session = Depends(get_db_session),
) -> LoginResponse:
    user = refresh_user_from_token(payload.refresh_token)
    session_id, created_at, session_info = get_refresh_session_info(payload.refresh_token)
    revoke_refresh_token(payload.refresh_token)
    request_context = resolve_request_context(request)
    session_context = _build_request_session_context(request_context, session_info)
    access_token, access_expire, refresh_token, refresh_expire, _ = issue_session_tokens(
        user,
        session_id=session_id,
        device_id=session_context["device_id"],
        device_name=session_context["device_name"],
        ip_address=session_context["ip_address"],
        user_agent=session_context["user_agent"],
        created_at=created_at,
    )
    log_auth_audit_event(
        session,
        actor=user.username,
        action="refresh_session",
        resource_type="user_session",
        resource_id=session_id,
        detail=build_refresh_audit_detail(
            session_id=session_id,
            **session_context,
        ),
    )
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        access_expires_at=access_expire.isoformat(),
        refresh_expires_at=refresh_expire.isoformat(),
        user=user,
    )


@router.post("/logout")
def logout(
    payload: LogoutRequest,
    request: Request,
    user: UserInfo = Depends(require_current_user),
    token_payload: dict = Depends(require_access_token_payload),
    session: Session = Depends(get_db_session),
) -> MessageResponse:
    request_context = resolve_request_context(request)
    revoke_token_payload(token_payload)
    if payload.refresh_token:
        revoke_refresh_token(payload.refresh_token)

    log_auth_audit_event(
        session,
        actor=user.username,
        action="logout",
        resource_type="user_session",
        resource_id=str(token_payload.get("sid") or user.username),
        detail=build_logout_audit_detail(
            session_id=str(token_payload.get("sid") or ""),
            **request_context,
        ),
    )
    return MessageResponse(message="已退出登录")


@router.get("/me")
def me(user: UserInfo = Depends(require_current_user)) -> UserInfo:
    return user


@router.get("/sessions/me")
def my_sessions(
    user: UserInfo = Depends(require_current_user),
    token_payload: dict = Depends(require_access_token_payload),
) -> list[SessionListItem]:
    current_session_id = str(token_payload.get("sid") or "")
    return build_session_list_items(list_user_sessions(user.username), current_session_id)
