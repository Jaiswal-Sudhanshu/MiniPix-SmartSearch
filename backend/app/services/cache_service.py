"""
Cache service.

Wraps Redis for two purposes:
  1. Caching answers to identical/near-identical queries (reduces LLM cost
     and latency for FAQ-style repeated questions).
  2. Backing the rate limiter (see app/middleware/rate_limiter.py).

Every method degrades gracefully if Redis is unreachable - caching is a
performance optimization, not a hard dependency, so a Redis outage must
never take the API down.
"""
import hashlib
import json
from functools import lru_cache
from typing import Optional

import redis

from app.core.config import settings
from app.core.logging_config import logger


@lru_cache
def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=2)


def _cache_key(question: str, filters: Optional[dict]) -> str:
    raw = f"{question.strip().lower()}|{json.dumps(filters or {}, sort_keys=True)}"
    return "chat:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()


def get_cached_answer(question: str, filters: Optional[dict] = None) -> Optional[dict]:
    try:
        client = get_redis_client()
        raw = client.get(_cache_key(question, filters))
        return json.loads(raw) if raw else None
    except redis.RedisError as exc:
        logger.warning(f"Redis unavailable on read, bypassing cache: {exc}")
        return None


def set_cached_answer(question: str, payload: dict, filters: Optional[dict] = None) -> None:
    try:
        client = get_redis_client()
        client.setex(_cache_key(question, filters), settings.REDIS_TTL_SECONDS, json.dumps(payload))
    except redis.RedisError as exc:
        logger.warning(f"Redis unavailable on write, skipping cache: {exc}")


def ping() -> bool:
    try:
        return get_redis_client().ping()
    except redis.RedisError:
        return False
