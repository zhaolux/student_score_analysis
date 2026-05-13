from __future__ import annotations

from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")

from fastapi import HTTPException

from backend.app.api.v1.batches import _delete_batch_and_log


class DummySession:
    def __init__(self) -> None:
        self.committed = False

    def commit(self) -> None:
        self.committed = True


def test_delete_batch_and_log_success(monkeypatch) -> None:
    audit_calls = []

    def fake_log_audit_event(session, **kwargs):  # noqa: ANN001
        audit_calls.append((session, kwargs))

    monkeypatch.setattr("backend.app.api.v1.batches.log_audit_event", fake_log_audit_event)

    session = DummySession()
    admin = SimpleNamespace(username="admin")

    response = _delete_batch_and_log(
        session=session,
        admin=admin,
        batch_id="batch-1",
        delete_fn=lambda _session, _batch_id: True,
        action="delete_exam_batch",
        resource_type="exam_batch",
        not_found_message="批次不存在",
        success_message="批次已删除",
    )

    assert response.success is True
    assert response.message == "批次已删除"
    assert session.committed is True
    assert audit_calls[0][1]["resource_id"] == "batch-1"


def test_delete_batch_and_log_not_found() -> None:
    session = DummySession()
    admin = SimpleNamespace(username="admin")

    with pytest.raises(HTTPException) as exc_info:
        _delete_batch_and_log(
            session=session,
            admin=admin,
            batch_id="batch-1",
            delete_fn=lambda _session, _batch_id: False,
            action="delete_exam_batch",
            resource_type="exam_batch",
            not_found_message="批次不存在",
            success_message="批次已删除",
        )

    assert exc_info.value.status_code == 404
