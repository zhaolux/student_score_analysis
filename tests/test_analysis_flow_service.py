from __future__ import annotations

import pytest

pytest.importorskip("pydantic")

from backend.app.schemas.score import ScoreItem
from backend.app.services import analysis_flow_service
from backend.app.services.analysis_flow_service import (
    build_analysis_audit_detail,
    build_async_upload_request_payload,
    build_multi_exam_audit_detail,
    build_score_analysis_audit_detail,
    dump_records,
    log_analysis_audit_event,
)


def test_dump_records_and_audit_details() -> None:
    records = [
        ScoreItem.model_validate({"姓名": "张三", "班级": "高一(1)班", "语文": 90, "数学": 91, "英语": 92}),
    ]

    dumped = dump_records(records)
    assert dumped == [{"姓名": "张三", "班级": "高一(1)班", "语文": 90.0, "数学": 91.0, "英语": 92.0}]

    audit_detail = build_analysis_audit_detail(batch_name="一模", record_count=1, filename="demo.xlsx")
    score_detail = build_score_analysis_audit_detail(batch_name="一模", record_count=1, filename="demo.xlsx")
    multi_detail = build_multi_exam_audit_detail(record_count=2, filename="trend.xlsx")
    payload = build_async_upload_request_payload(batch_name="一模", filename="demo.xlsx", records=dumped)

    assert audit_detail == {"batch_name": "一模", "record_count": 1, "filename": "demo.xlsx"}
    assert score_detail == {"batch_name": "一模", "record_count": 1, "filename": "demo.xlsx"}
    assert multi_detail == {"record_count": 2, "filename": "trend.xlsx"}
    assert payload == {
        "batch_name": "一模",
        "async_mode": True,
        "filename": "demo.xlsx",
        "records": dumped,
    }


def test_analysis_audit_detail_helpers_share_shape() -> None:
    base = build_analysis_audit_detail(batch_name="一模", record_count=2)
    score = build_score_analysis_audit_detail(batch_name="一模", record_count=2)
    multi = build_multi_exam_audit_detail(record_count=2)

    assert base == {"batch_name": "一模", "record_count": 2}
    assert score == {"batch_name": "一模", "record_count": 2}
    assert multi == {"record_count": 2}


def test_log_analysis_audit_event(monkeypatch) -> None:
    calls: list[dict] = []

    def fake_log_audit_event(session, **kwargs):  # noqa: ANN001
        calls.append({"session": session, **kwargs})

    class DummySession:
        def __init__(self) -> None:
            self.committed = False

        def commit(self) -> None:
            self.committed = True

    monkeypatch.setattr(analysis_flow_service, "log_audit_event", fake_log_audit_event)

    session = DummySession()
    log_analysis_audit_event(
        session,
        actor="alice",
        action="analyze_scores",
        resource_type="exam_batch",
        resource_id="batch-1",
        detail={"record_count": 1},
    )

    assert session.committed is True
    assert calls[0]["actor"] == "alice"
