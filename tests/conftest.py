from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

MISSING_BACKEND_DEPS = [name for name in ("fastapi", "sqlalchemy") if importlib.util.find_spec(name) is None]

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def pytest_ignore_collect(collection_path, config):  # type: ignore[override]
    if not MISSING_BACKEND_DEPS:
        return False

    ignored = {"test_routes.py", "test_task_service.py"}
    return collection_path.name in ignored
