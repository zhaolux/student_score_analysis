from __future__ import annotations

from backend.app.core.json_utils import dump_json_object, load_json_object, load_json_object_list


def test_load_json_object_handles_invalid_payloads() -> None:
    assert load_json_object(None) == {}
    assert load_json_object("") == {}
    assert load_json_object("not-json") == {}
    assert load_json_object('["not", "a", "dict"]') == {}


def test_dump_json_object_serializes_dict() -> None:
    assert dump_json_object({"a": 1, "b": "x"}) == '{"a": 1, "b": "x"}'
    assert dump_json_object(None) is None


def test_load_json_object_list_filters_invalid_items() -> None:
    assert load_json_object_list(None) == []
    assert load_json_object_list("") == []
    assert load_json_object_list("not-json") == []
    assert load_json_object_list('{"a": 1}') == []
    assert load_json_object_list('[{"a": 1}, "x", {"b": 2}]') == [{"a": 1}, {"b": 2}]
