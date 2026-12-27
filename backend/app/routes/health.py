"""Health and readiness probes."""
from fastapi import APIRouter
from sqlalchemy import text

from app.db import engine
from app.redis_client import redis_client, redis_available

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "ask-for-the-title"}


@router.get("/readyz")
async def readyz() -> dict[str, object]:
    database, cache = "ok", "ok" if redis_available else "degraded"
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception:
        database = "unavailable"
    if redis_client is not None:
        try:
            await redis_client.ping()
        except Exception:
            cache = "unavailable"
    status = "ok" if database == "ok" and cache == "ok" else "degraded"
    return {"status": status, "database": database, "redis": cache}
