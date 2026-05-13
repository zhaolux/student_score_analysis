from __future__ import annotations

import pytest

pytest.importorskip("pydantic")

from backend.app.services.auth_flow_service import (
    build_login_audit_detail,
    build_logout_audit_detail,
    build_session_audit_detail,
    build_refresh_audit_detail,
    build_session_list_item,
    build_session_list_items,
    build_user_create_audit_detail,
    build_user_list_items,
    build_user_session_revoke_detail,
    log_auth_audit_event,
    resolve_session_context,
)


def test_build_auth_flow_helpers() -> None:
    login_detail = build_login_audit_detail(
        session_id="session-1",
        device_id="device-1",
        device_name="Laptop",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    refresh_detail = build_refresh_audit_detail(
        session_id="session-1",
        device_id="device-1",
        device_name="Laptop",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    logout_detail = build_logout_audit_detail(
        session_id="session-1",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    session_item = build_session_list_item(
        {
            "session_id": "session-1",
            "username": "alice",
            "name": "Alice",
            "role": "teacher",
            "created_at": "2026-05-13T10:00:00",
            "last_seen_at": "2026-05-13T10:10:00",
            "access_expires_at": "2026-05-13T12:00:00",
            "refresh_expires_at": "2026-05-13T18:00:00",
        },
        current_session_id="session-1",
    )
    revoke_detail = build_user_session_revoke_detail("127.0.0.1")
    create_detail = build_user_create_audit_detail("teacher", "alice@example.com")

    assert login_detail["session_id"] == "session-1"
    assert refresh_detail == login_detail
    assert logout_detail == {
        "session_id": "session-1",
        "ip_address": "127.0.0.1",
        "user_agent": "pytest",
    }
    assert build_session_audit_detail(session_id="session-1", ip_address="127.0.0.1") == {
        "session_id": "session-1",
        "device_id": None,
        "device_name": None,
        "ip_address": "127.0.0.1",
        "user_agent": None,
    }
    assert session_item.current is True
    assert revoke_detail == {"ip_address": "127.0.0.1"}
    assert create_detail == {"role": "teacher", "email": "alice@example.com"}

    session_items = build_session_list_items(
        [
            {
                "session_id": "session-1",
                "username": "alice",
                "name": "Alice",
                "role": "teacher",
                "created_at": "2026-05-13T10:00:00",
                "last_seen_at": "2026-05-13T10:10:00",
                "access_expires_at": "2026-05-13T12:00:00",
                "refresh_expires_at": "2026-05-13T18:00:00",
            },
            {
                "session_id": "session-2",
                "username": "alice",
                "name": "Alice",
                "role": "teacher",
                "created_at": "2026-05-13T10:05:00",
                "last_seen_at": "2026-05-13T10:15:00",
                "access_expires_at": "2026-05-13T12:05:00",
                "refresh_expires_at": "2026-05-13T18:05:00",
            },
        ],
        current_session_id="session-2",
    )
    user_items = build_user_list_items(
        [
            type("User", (), {"username": "alice", "name": "Alice", "email": "alice@example.com", "role": "teacher"})(),
        ]
    )

    assert session_items[0].current is False
    assert session_items[1].current is True
    assert user_items[0].username == "alice"

    context = resolve_session_context(
        {
            "device_id": "device-1",
            "device_name": "Laptop",
            "ip_address": "10.0.0.1",
            "user_agent": "pytest",
        },
        ip_address=None,
        user_agent=None,
    )
    fallback_context = resolve_session_context(None, ip_address="10.0.0.2", user_agent="pytest-2")

    assert context["device_id"] == "device-1"
    assert context["ip_address"] == "10.0.0.1"
    assert fallback_context["device_name"] is None


def test_log_auth_audit_event(monkeypatch) -> None:
    calls: list[dict] = []

    def fake_log_audit_event(session, **kwargs):  # noqa: ANN001
        calls.append({"session": session, **kwargs})

    class DummySession:
        def __init__(self) -> None:
            self.committed = False

        def commit(self) -> None:
            self.committed = True

    monkeypatch.setattr("backend.app.services.auth_flow_service.log_audit_event", fake_log_audit_event)

    session = DummySession()
    log_auth_audit_event(
        session,
        actor="admin",
        action="create_user",
        resource_type="user",
        resource_id="alice",
        detail={"role": "teacher"},
    )

    assert session.committed is True
    assert calls[0]["actor"] == "admin"
