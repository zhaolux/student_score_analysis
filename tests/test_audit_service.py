from __future__ import annotations

from datetime import datetime

import pytest

pytest.importorskip("sqlalchemy")

from backend.app.services.audit_service import AuditLogQuery, build_audit_log_query


def test_build_audit_log_query() -> None:
    query = build_audit_log_query(
        limit=20,
        actor="alice",
        action="login_success",
        resource_type="user_session",
        date_from=datetime(2026, 5, 12, 10, 0, 0),
        date_to=datetime(2026, 5, 12, 12, 0, 0),
    )

    assert query == AuditLogQuery(
        limit=20,
        actor="alice",
        action="login_success",
        resource_type="user_session",
        date_from=datetime(2026, 5, 12, 10, 0, 0),
        date_to=datetime(2026, 5, 12, 12, 0, 0),
    )
