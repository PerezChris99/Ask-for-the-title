"""FastAPI application entry point."""

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text

from app.config import settings
from app.db import engine
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.rate_limiter import limiter
from app.redis_client import close_redis, connect_redis
from app.routes.auth import router as auth_router
from app.routes.calls import router as calls_router
from app.routes.debrief_page import router as debrief_router
from app.routes.health import router as health_router
from app.routes.sms import router as sms_router
from app.routes.twiml import router as twiml_router
from app.routes.ws import router as ws_router
from app.services.adk_service import close_adk_runners
from app.services.retention_service import delete_expired_call_data

logger = logging.getLogger(__name__)
STATIC_DIR = Path(__file__).resolve().parent / "static"


async def _retention_loop() -> None:
    while True:
        try:
            await delete_expired_call_data()
        except Exception:
            logger.exception("retention_cleanup_failed")
        await asyncio.sleep(settings.retention_interval_hours * 3600)


@asynccontextmanager
async def lifespan(_: FastAPI):
    retention_task: asyncio.Task | None = None
    await connect_redis()
    try:
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
            database_ready = True
        except Exception as exc:
            database_ready = False
            logger.exception("database_startup_check_failed")
            if settings.is_production:
                raise RuntimeError("PostgreSQL is required before accepting production traffic") from exc
        if database_ready:
            if settings.is_production:
                await delete_expired_call_data()
            retention_task = asyncio.create_task(_retention_loop())
        yield
    finally:
        if retention_task is not None:
            retention_task.cancel()
            try:
                await retention_task
            except asyncio.CancelledError:
                pass
        await close_adk_runners()
        await close_redis()
        await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="A voice-first land-fraud awareness NPC.",
    lifespan=lifespan,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.allowed_frontend_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(calls_router)
app.include_router(sms_router)
app.include_router(twiml_router)
app.include_router(ws_router)
app.include_router(debrief_router)

if (STATIC_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")
if (STATIC_DIR / "images").is_dir():
    app.mount("/images", StaticFiles(directory=STATIC_DIR / "images"), name="images")


@app.get("/", include_in_schema=False)
async def index_redirect():
    return RedirectResponse("/debrief", status_code=307)


@app.get("/favicon.svg", include_in_schema=False)
async def favicon():
    favicon_file = STATIC_DIR / "favicon.svg"
    if favicon_file.is_file():
        from fastapi.responses import FileResponse

        return FileResponse(favicon_file, media_type="image/svg+xml")
    raise HTTPException(status_code=404, detail="Favicon not found")


@app.get("/{full_path:path}", include_in_schema=False)
async def spa_fallback(full_path: str):
    if full_path.startswith(("api/", "assets/", "images/", "twilio/")) or full_path in {
        "ws",
        "favicon.svg",
    }:
        raise HTTPException(status_code=404, detail="Not found")
    index_file = STATIC_DIR / "index.html"
    if index_file.is_file():
        from fastapi.responses import FileResponse

        return FileResponse(index_file)
    raise HTTPException(status_code=404, detail="Frontend has not been built yet")
