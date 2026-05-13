from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("yaml")

import yaml
from backend.app.core import security
from backend.app.schemas.auth import UserInfo


def _write_users_file(path: Path, users: dict) -> None:
    path.write_text(
        yaml.safe_dump({"credentials": {"usernames": users}}, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )


def test_create_user_and_password_versioning(tmp_path, monkeypatch) -> None:
    users_file = tmp_path / "users.yaml"
    monkeypatch.setattr(security.settings, "auth_users_file", str(users_file), raising=False)

    user = security.create_user(
        username="alice",
        password="secret123",
        name="Alice",
        email="alice@example.com",
        role="teacher",
    )

    assert user.username == "alice"
    assert users_file.exists()

    created = yaml.safe_load(users_file.read_text(encoding="utf-8"))
    assert created["credentials"]["usernames"]["alice"]["session_version"] == 0
    assert security.authenticate_user("alice", "secret123") is not None

    security.reset_user_password("alice", "secret456")
    reset_payload = yaml.safe_load(users_file.read_text(encoding="utf-8"))
    alice = reset_payload["credentials"]["usernames"]["alice"]
    assert alice["session_version"] == 1
    assert security.verify_password("secret456", alice["password"]) is True

    security.change_user_password("alice", "secret456", "secret789")
    changed_payload = yaml.safe_load(users_file.read_text(encoding="utf-8"))
    alice = changed_payload["credentials"]["usernames"]["alice"]
    assert alice["session_version"] == 2
    assert security.verify_password("secret789", alice["password"]) is True


def test_create_access_token_includes_session_version(tmp_path, monkeypatch) -> None:
    users_file = tmp_path / "users.yaml"
    _write_users_file(
        users_file,
        {
            "alice": {
                "name": "Alice",
                "email": "alice@example.com",
                "password": security.hash_password("secret123"),
                "role": "teacher",
                "session_version": 3,
            }
        },
    )
    monkeypatch.setattr(security.settings, "auth_users_file", str(users_file), raising=False)
    monkeypatch.setattr(security.settings, "jwt_secret_key", "unit-test-secret", raising=False)

    token, expire, payload = security.create_access_token(
        UserInfo(username="alice", name="Alice", email="alice@example.com", role="teacher"),
        "session-1",
    )

    assert expire.tzinfo is not None
    assert payload["type"] == "access"
    assert payload["sid"] == "session-1"
    assert payload["sv"] == 3
    decoded = security.decode_token(token)
    assert decoded["sub"] == "alice"
    assert decoded["type"] == "access"
    assert decoded["sv"] == 3


def test_refresh_and_revoke_refresh_token(monkeypatch) -> None:
    payload = {
        "sub": "alice",
        "name": "Alice",
        "email": "alice@example.com",
        "role": "teacher",
        "sid": "session-1",
        "sv": 2,
        "type": "refresh",
        "jti": "refresh-jti",
    }

    monkeypatch.setattr(security, "decode_token", lambda token: payload.copy())
    monkeypatch.setattr(security, "_is_token_revoked", lambda _payload: False)
    monkeypatch.setattr(security, "_validate_active_session", lambda _payload: None)
    monkeypatch.setattr(
        security,
        "_get_user_record",
        lambda username: {"session_version": 2} if username == "alice" else None,
    )
    monkeypatch.setattr(security, "_get_session_version", lambda record: int(record.get("session_version", 0)))
    monkeypatch.setattr(security, "_delete_session", lambda username, session_id: deleted.append((username, session_id)))
    monkeypatch.setattr(security, "revoke_token_payload", lambda _payload: revoked.append(True))

    deleted: list[tuple[str, str]] = []
    revoked: list[bool] = []

    user = security.refresh_user_from_token("refresh-token")
    revoked_user = security.revoke_refresh_token("refresh-token")

    assert user.username == "alice"
    assert revoked_user.username == "alice"
    assert revoked == [True]
    assert deleted == [("alice", "session-1")]


def test_list_user_sessions_sorts_by_last_seen(monkeypatch) -> None:
    sessions = [
        {"session_id": "s-1", "last_seen_at": "2026-05-10T10:00:00+00:00"},
        {"session_id": "s-2", "last_seen_at": "2026-05-11T10:00:00+00:00"},
        {"session_id": "s-3", "last_seen_at": "2026-05-09T10:00:00+00:00"},
    ]
    monkeypatch.setattr(security, "list_cache_json", lambda prefix: sessions)

    result = security.list_user_sessions("alice")

    assert [item["session_id"] for item in result] == ["s-2", "s-1", "s-3"]


def test_revoke_user_session_revokes_both_tokens(monkeypatch) -> None:
    session_record = {
        "access_jti": "access-jti",
        "refresh_jti": "refresh-jti",
        "access_expires_at": "2026-05-12T10:00:00+00:00",
        "refresh_expires_at": "2026-05-13T10:00:00+00:00",
    }
    revoked_calls: list[tuple[str, str, int]] = []
    deleted_calls: list[tuple[str, str]] = []

    monkeypatch.setattr(security, "_get_session_json", lambda username, session_id: session_record)
    monkeypatch.setattr(
        security,
        "set_cache_value",
        lambda key, value, ttl_seconds: revoked_calls.append((key, value, ttl_seconds)),
    )
    monkeypatch.setattr(security, "_delete_session", lambda username, session_id: deleted_calls.append((username, session_id)))

    assert security.revoke_user_session("alice", "session-1") is True
    assert deleted_calls == [("alice", "session-1")]
    assert [item[0] for item in revoked_calls] == [
        "auth:revoked:access-jti",
        "auth:revoked:refresh-jti",
    ]
