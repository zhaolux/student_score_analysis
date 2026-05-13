from __future__ import annotations

from backend.app.core import cache


class DummyRedis:
    def __init__(self) -> None:
        self.store: dict[str, str] = {}

    def get(self, key: str) -> str | None:
        return self.store.get(key)

    def setex(self, key: str, ttl_seconds: int, value: str) -> None:
        self.store[key] = value

    def scan_iter(self, pattern: str):
        prefix = pattern.rstrip("*")
        for key in list(self.store.keys()):
            if key.startswith(prefix):
                yield key

    def delete(self, key: str) -> None:
        self.store.pop(key, None)


def test_cache_json_roundtrip(monkeypatch) -> None:
    client = DummyRedis()
    monkeypatch.setattr(cache, "_redis_client", client)

    cache.set_cache_json("demo", {"a": 1})
    assert cache.get_cache_json("demo") == {"a": 1}


def test_list_cache_json_handles_mixed_payloads(monkeypatch) -> None:
    client = DummyRedis()
    client.store["prefix:ok"] = '{"a": 1}'
    client.store["prefix:bad"] = "not-json"
    monkeypatch.setattr(cache, "_redis_client", client)

    assert cache.list_cache_json("prefix:") == [{"a": 1}, {}]
