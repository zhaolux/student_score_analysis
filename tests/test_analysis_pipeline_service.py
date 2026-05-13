from __future__ import annotations

from typing import get_origin

import pytest

pytest.importorskip("pandas")
pytest.importorskip("sqlalchemy")

from backend.app.services import analysis_pipeline_service


class DummyRecord:
    def __init__(self, payload):
        self._payload = payload

    def to_analysis_dict(self):
        return self._payload


def test_build_analysis_dataframe() -> None:
    frame = analysis_pipeline_service.build_analysis_dataframe(
        [
            DummyRecord({"姓名": "张三", "班级": "高一(1)班", "语文": 90}),
            DummyRecord({"姓名": "李四", "班级": "高一(2)班", "语文": 80}),
        ]
    )

    assert list(frame.columns) == ["姓名", "班级", "语文"]
    assert frame.iloc[0]["姓名"] == "张三"


def test_persist_analysis_helpers_delegate(monkeypatch) -> None:
    calls: list[tuple[str, dict]] = []

    class DummyBatch:
        def __init__(self, batch_id: str) -> None:
            self.id = batch_id

    def fake_create_exam_batch(**kwargs):
        calls.append(("create_exam", kwargs))
        return DummyBatch("batch-1")

    def fake_save_student_scores(**kwargs):
        calls.append(("save_student", kwargs))

    def fake_create_multi_exam_batch(**kwargs):
        calls.append(("create_multi", kwargs))
        return DummyBatch("multi-1")

    def fake_save_multi_exam_scores(**kwargs):
        calls.append(("save_multi", kwargs))

    monkeypatch.setattr(analysis_pipeline_service, "create_exam_batch", fake_create_exam_batch)
    monkeypatch.setattr(analysis_pipeline_service, "save_student_scores", fake_save_student_scores)
    monkeypatch.setattr(analysis_pipeline_service, "create_multi_exam_batch", fake_create_multi_exam_batch)
    monkeypatch.setattr(analysis_pipeline_service, "save_multi_exam_scores", fake_save_multi_exam_scores)

    class DummySession:
        def __init__(self) -> None:
            self.committed = False

        def commit(self) -> None:
            self.committed = True

    single_batch_id = analysis_pipeline_service.persist_single_exam_analysis(
        DummySession(),
        batch_name="单次",
        source_type="manual",
        records=[DummyRecord({"姓名": "张三"})],
        analyzed_rows=[{"姓名": "张三"}],
    )
    multi_batch_id = analysis_pipeline_service.persist_multi_exam_analysis(
        DummySession(),
        batch_name="多次",
        source_type="upload",
        records=[DummyRecord({"姓名": "张三"})],
        analyzed_rows=[{"姓名": "张三"}],
    )

    assert single_batch_id == "batch-1"
    assert multi_batch_id == "multi-1"
    assert ("create_exam",) == (calls[0][0],)
    assert ("save_student",) == (calls[1][0],)
    assert ("create_multi",) == (calls[2][0],)
    assert ("save_multi",) == (calls[3][0],)


def test_analysis_pipeline_protocol_aliases_exist() -> None:
    assert get_origin(analysis_pipeline_service.AnalysisBatchPayload) is dict
