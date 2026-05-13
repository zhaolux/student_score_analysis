from __future__ import annotations

import logging

import redis

from backend.app.core.config import get_settings
from backend.app.core.json_utils import dump_json_object, load_json_object, load_json_object_list
from backend.app.core.types import JsonObject

logger = logging.getLogger(__name__)
settings = get_settings()
_redis_client: redis.Redis | None = None


def get_redis_client() -> redis.Redis | None:
    global _redis_client
    if _redis_client is not None:
        return _redis_client

    try:
        _redis_client = redis.Redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
        _redis_client.ping()
        return _redis_client
    except redis.RedisError as exc:
        logger.warning("Redis unavailable, cache disabled: %s", exc)
        _redis_client = None
        return None


def get_cache_json(key: str) -> JsonObject | None:
    client = get_redis_client()
    if client is None:
        return None

    payload = client.get(key)
    if not payload:
        return None
    return load_json_object(payload)


def set_cache_json(key: str, value: JsonObject, ttl_seconds: int = 3600) -> None:
    client = get_redis_client()
    if client is None:
        return

    client.setex(key, ttl_seconds, dump_json_object(value) or "{}")


def get_cache_value(key: str) -> str | None:
    client = get_redis_client()
    if client is None:
        return None
    return client.get(key)


def set_cache_value(key: str, value: str, ttl_seconds: int) -> None:
    client = get_redis_client()
    if client is None:
        return
    client.setex(key, ttl_seconds, value)


def delete_cache_key(key: str) -> None:
    client = get_redis_client()
    if client is None:
        return
    client.delete(key)


def list_cache_json(prefix: str) -> list[JsonObject]:
    client = get_redis_client()
    if client is None:
        return []

    items: list[JsonObject] = []
    for key in client.scan_iter(f"{prefix}*"):
        payload = client.get(key)
        if not payload:
            continue
        items.append(load_json_object(payload))
    return items
