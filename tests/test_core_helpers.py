from __future__ import annotations

import pytest

pytest.importorskip("fastapi")

from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient

from backend.app.core.middleware import RequestIdMiddleware
from backend.app.core.security import hash_password, verify_password
from backend.app.api.v1.common import (
    AuditLogView,
    build_audit_log_views,
    build_session_detail,
    resolve_report_file,
    resolve_request_context,
)


def test_password_hash_roundtrip() -> None:
    hashed = hash_password("sample123")
    assert hashed.startswith("pbkdf2_sha256$")
    assert verify_password("sample123", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_build_session_detail() -> None:
    detail = build_session_detail(
        session_id="session-1",
        device_id="device-1",
        device_name="Laptop",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )

    assert detail == {
        "session_id": "session-1",
        "device_id": "device-1",
        "device_name": "Laptop",
        "ip_address": "127.0.0.1",
        "user_agent": "pytest",
    }


def test_resolve_report_file_blocks_path_traversal(tmp_path, monkeypatch) -> None:
    reports_root = tmp_path / "reports"
    reports_root.mkdir()
    report_file = reports_root / "demo.xlsx"
    report_file.write_text("demo", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert resolve_report_file("reports/demo.xlsx") == report_file.resolve()

    with pytest.raises(HTTPException):
        resolve_report_file("../outside.xlsx")


def test_resolve_request_context_reads_headers() -> None:
    app = FastAPI()

    @app.get("/context")
    async def context(request: Request) -> dict[str, str | None]:
        resolved = resolve_request_context(request)
        return {
            "ip_address": resolved["ip_address"],
            "user_agent": resolved["user_agent"],
        }

    client = TestClient(app)
    response = client.get("/context", headers={"X-Forwarded-For": "10.0.0.1", "User-Agent": "pytest"})

    assert response.status_code == 200
    assert response.json() == {"ip_address": "10.0.0.1", "user_agent": "pytest"}


def test_request_id_middleware_exposes_request_id() -> None:
    app = FastAPI()
    app.add_middleware(RequestIdMiddleware)

    @app.get("/ping")
    async def ping(request: Request) -> dict[str, str | None]:
        return {"request_id": getattr(request.state, "request_id", None)}

    client = TestClient(app)
    response = client.get("/ping", headers={"X-Request-ID": "trace-123"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "trace-123"
    assert response.json()["request_id"] == "trace-123"


def test_build_audit_log_views() -> None:
    class DummyLog:
        def __init__(self) -> None:
            self.id = 1
            self.actor = "alice"
            self.action = "login_success"
            self.resource_type = "user_session"
            self.resource_id = "session-1"
            self.detail = "{}"
            self.created_at = type("T", (), {"isoformat": lambda self: "2026-05-12T10:00:00"})()

    views = build_audit_log_views([DummyLog()])

    assert views == [
        AuditLogView(
            id=1,
            actor="alice",
            action="login_success",
            resource_type="user_session",
            resource_id="session-1",
            detail="{}",
            created_at="2026-05-12T10:00:00",
        )
    ]
