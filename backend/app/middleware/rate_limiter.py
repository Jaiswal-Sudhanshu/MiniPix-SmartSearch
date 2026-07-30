"""
Rate limiting.

Uses slowapi (a Flask-limiter-style wrapper for Starlette/FastAPI) backed
by Redis, so limits are enforced consistently across multiple API replicas
rather than per-process in memory.
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=settings.REDIS_URL,
    default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"],
)
