"""Redis lifecycle; production startup fails closed without durable session state."""

import logging

from redis.asyncio import Redis, from_url

from app.config import settings

logger = logging.getLogger(__name__)
redis_client: Redis | None = None
redis_available = False


async def connect_redis() -> None:
    global redis_client, redis_available
    redis_client = from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=2)
    try:
        await redis_client.ping()
        redis_available = True
        logger.info("redis_connected")
    except Exception as error:
        redis_available = False
        logger.exception("redis_unavailable")
        if settings.is_production:
            await redis_client.aclose()
            redis_client = None
            raise RuntimeError("Redis is required for production call-session persistence") from error


async def close_redis() -> None:
    global redis_client, redis_available
    if redis_client is not None:
        await redis_client.aclose()
    redis_client = None
    redis_available = False
