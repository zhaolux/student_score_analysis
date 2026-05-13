from __future__ import annotations

from sqlalchemy.orm import Session

from backend.app.core.types import JsonObject
from backend.app.schemas.auth import SessionListItem, UserInfo, UserListItem
from backend.app.services.audit_service import log_audit_event


def _build_session_audit_detail(session_id: str, **fields: object) -> JsonObject:
    return {"session_id": session_id, **fields}


def build_session_audit_detail(
    *,
    session_id: str,
    device_id: str | None = None,
    device_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> JsonObject:
    return _build_session_audit_detail(
        session_id,
        device_id=device_id,
        device_name=device_name,
        ip_address=ip_address,
        user_agent=user_agent,
    )


def build_login_audit_detail(
    *,
    session_id: str,
    device_id: str | None,
    device_name: str | None,
    ip_address: str | None,
    user_agent: str | None,
) -> JsonObject:
    return build_session_audit_detail(
        session_id=session_id,
        device_id=device_id,
        device_name=device_name,
        ip_address=ip_address,
        user_agent=user_agent,
    )


def build_refresh_audit_detail(
    *,
    session_id: str,
    device_id: str | None,
    device_name: str | None,
    ip_address: str | None,
    user_agent: str | None,
) -> JsonObject:
    return build_session_audit_detail(
        session_id=session_id,
        device_id=device_id,
        device_name=device_name,
        ip_address=ip_address,
        user_agent=user_agent,
    )


def build_logout_audit_detail(
    *,
    session_id: str,
    ip_address: str | None,
    user_agent: str | None,
) -> JsonObject:
    detail = build_session_audit_detail(
        session_id=session_id,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    detail.pop("device_id", None)
    detail.pop("device_name", None)
    return detail


def build_session_list_item(session: JsonObject, current_session_id: str | None = None) -> SessionListItem:
    return SessionListItem(
        session_id=session.get("session_id", ""),
        username=session.get("username", ""),
        name=session.get("name", ""),
        role=session.get("role", ""),
        device_id=session.get("device_id"),
        device_name=session.get("device_name"),
        ip_address=session.get("ip_address"),
        user_agent=session.get("user_agent"),
        created_at=session.get("created_at", ""),
        last_seen_at=session.get("last_seen_at", ""),
        access_expires_at=session.get("access_expires_at", ""),
        refresh_expires_at=session.get("refresh_expires_at", ""),
        current=session.get("session_id") == current_session_id if current_session_id else False,
    )


def build_session_list_items(
    sessions: list[JsonObject],
    current_session_id: str | None = None,
) -> list[SessionListItem]:
    return [build_session_list_item(session, current_session_id) for session in sessions]


def build_user_list_items(users: list[UserInfo]) -> list[UserListItem]:
    return [UserListItem(username=user.username, name=user.name, email=user.email, role=user.role) for user in users]


def build_user_session_revoke_detail(ip_address: str | None) -> JsonObject:
    return {"ip_address": ip_address}


def build_user_create_audit_detail(role: str, email: str | None) -> JsonObject:
    return {"role": role, "email": email}


def resolve_session_context(
    session_info: JsonObject | None,
    *,
    ip_address: str | None,
    user_agent: str | None,
) -> JsonObject:
    if not isinstance(session_info, dict):
        return {
            "device_id": None,
            "device_name": None,
            "ip_address": ip_address,
            "user_agent": user_agent,
        }

    return {
        "device_id": session_info.get("device_id"),
        "device_name": session_info.get("device_name"),
        "ip_address": ip_address or session_info.get("ip_address"),
        "user_agent": user_agent or session_info.get("user_agent"),
    }


def log_auth_audit_event(
    session: Session,
    *,
    actor: str,
    action: str,
    resource_type: str,
    resource_id: str,
    detail: JsonObject | None = None,
) -> None:
    log_audit_event(
        session,
        actor=actor,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        detail=detail,
    )
    session.commit()
