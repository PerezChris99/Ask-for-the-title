"""Small async IP limiter for WebSocket handshakes and HTTP callbacks."""

import time
from collections import defaultdict, deque

import app.redis_client as cache
from app.config import settings

_local_hits: dict[str, deque[float]] = defaultdict(deque)


async def allow_request(key: str, limit: int | None = None, window_seconds: int = 60) -> bool:
    maximum = limit or settings.rate_limit_per_minute
    redis_key = f"rate:{key}"
    if cache.redis_client is not None and cache.redis_available:
        try:
            count = await cache.redis_client.incr(redis_key)
            if count == 1:
                await cache.redis_client.expire(redis_key, window_seconds)
            return int(count) <= maximum
        except Exception:
            if settings.is_production:
                return False
    elif settings.is_production:
        return False

    now = time.monotonic()
    hits = _local_hits[redis_key]
    while hits and hits[0] <= now - window_seconds:
        hits.popleft()
    if len(hits) >= maximum:
        return False
    hits.append(now)
    return True
