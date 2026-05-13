from __future__ import annotations

import pytest

pytest.importorskip("pydantic")

from backend.app.schemas.common import MessageResponse
from backend.app.schemas.common import SimpleActionResponse


def test_message_response() -> None:
    response = MessageResponse(message="ok")

    assert response.message == "ok"


def test_simple_action_response_inherits_message() -> None:
    response = SimpleActionResponse(success=True, message="done", task_id="task-1")

    assert response.success is True
    assert response.message == "done"
    assert response.task_id == "task-1"
