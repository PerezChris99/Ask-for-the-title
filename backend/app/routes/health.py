"""Health and readiness probes."""

from fastapi import APIRouter, Response, status
from sqlalchemy import text

import app.redis_client as cache
from app.db import engine

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "ask-for-the-title"}


@router.get("/readyz")
async def readyz(response: Response) -> dict[str, object]:
    database, redis = "ok", "ok" if cache.redis_available else "degraded"
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception:
        database = "unavailable"
    if cache.redis_client is not None:
        try:
            await cache.redis_client.ping()
        except Exception:
            redis = "unavailable"
    elif cache.redis_available:
        redis = "unavailable"
    ok = database == "ok" and redis == "ok"
    if not ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "ok" if ok else "degraded", "database": database, "redis": redis}
