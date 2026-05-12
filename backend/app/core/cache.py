"""
app/core/cache.py
──────────────────
Redis client factory for response caching.
Separate from ARQ (which has its own pool in workers/queue.py).

Usage in routes (via dependency injection):
    from app.api.deps import CacheDep
    async def my_route(cache: CacheDep):
        cached = await cache.get("some-key")
"""

from typing import AsyncGenerator

import redis.asyncio as aioredis
from redis.asyncio import Redis

from app.core.config import settings

# ── Connection Pool ───────────────────────────────────────────────
# Shared pool — created once, reused across all requests.
_redis_pool: Redis | None = None


def get_redis_pool() -> Redis:
    """Return a shared async Redis connection pool (lazy initialization)."""
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
        )
    return _redis_pool


async def close_redis_pool() -> None:
    """Call on app shutdown to cleanly close the pool."""
    global _redis_pool
    if _redis_pool is not None:
        await _redis_pool.aclose()
        _redis_pool = None


# ── Dependency Generator ──────────────────────────────────────────
async def get_cache() -> AsyncGenerator[Redis, None]:
    """
    FastAPI dependency: yields a Redis client.
    The pool is reused — this does NOT open a new connection per request.
    """
    yield get_redis_pool()


# ── Cache Key Helpers ─────────────────────────────────────────────

def analytics_key(scope: str, entity_id: str) -> str:
    """Build a namespaced cache key for analytics snapshots."""
    return f"analytics:{scope}:{entity_id}"


def user_session_key(user_id: str) -> str:
    """Build a cache key for user session data."""
    return f"session:{user_id}"
