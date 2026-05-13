from __future__ import annotations

from types import SimpleNamespace

import pytest

pytest.importorskip("pydantic")

from backend.app.repositories.task_mapper import build_task_list_item, build_task_list_items


def test_build_task_list_item() -> None:
    task = SimpleNamespace(
        id="task-1",
        task_name="导出报告",
        task_type="single_report_export",
        status="SUCCESS",
        exam_batch_id="batch-1",
        result_payload='{"file_path": "reports/demo.xlsx"}',
        error_message=None,
        created_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:00:00"),
        updated_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:01:00"),
    )

    item = build_task_list_item(task)

    assert item.task_id == "task-1"
    assert item.result_path == "reports/demo.xlsx"


def test_build_task_list_items() -> None:
    task = SimpleNamespace(
        id="task-2",
        task_name="分析任务",
        task_type="score_analysis",
        status="PENDING",
        exam_batch_id=None,
        result_payload=None,
        error_message=None,
        created_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:00:00"),
        updated_at=SimpleNamespace(isoformat=lambda: "2026-05-12T10:01:00"),
    )

    items = build_task_list_items([task])

    assert len(items) == 1
    assert items[0].status == "PENDING"
