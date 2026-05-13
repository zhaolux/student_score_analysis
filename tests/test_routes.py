from __future__ import annotations

from backend.app.main import app


def test_api_routes_are_registered() -> None:
    paths = {route.path for route in app.routes}

    expected_paths = {
        "/health",
        "/scores/analyze",
        "/scores/analyze/async",
        "/scores/analyze/upload",
        "/scores/batches",
        "/scores/batches/{batch_id}",
        "/scores/tasks",
        "/scores/tasks/{task_id}",
        "/scores/tasks/{task_id}/retry",
        "/scores/trends/analyze",
        "/scores/trends/upload",
        "/scores/trends/batches",
        "/scores/trends/batches/{batch_id}",
        "/scores/trends/batches/{batch_id}/export",
        "/scores/audit",
        "/scores/audit/export",
        "/auth/login",
        "/auth/refresh",
        "/auth/logout",
        "/auth/users",
        "/auth/users/{username}/sessions",
        "/auth/users/{username}/sessions/{session_id}/revoke",
        "/reports/download",
    }

    missing = expected_paths - paths
    assert not missing, f"Missing routes: {sorted(missing)}"
