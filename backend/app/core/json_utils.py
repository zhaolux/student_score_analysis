from __future__ import annotations

import json

from backend.app.core.types import JsonObject


def load_json_object(raw_json: str | None) -> JsonObject:
    if not raw_json:
        return {}
    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}


def dump_json_object(value: JsonObject | None) -> str | None:
    if value is None:
        return None
    return json.dumps(value, ensure_ascii=False)


def load_json_object_list(raw_json: str | None) -> list[JsonObject]:
    if not raw_json:
        return []
    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError:
        return []
    if not isinstance(payload, list):
        return []
    return [item for item in payload if isinstance(item, dict)]
