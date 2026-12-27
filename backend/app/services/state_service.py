"""Redis-backed call state; memory fallback is local-development-only."""
import logging

import app.redis_client as cache
from app.config import settings
from app.schemas.session import SessionState
from app.services.flag_service import initialise_flags

logger = logging.getLogger(__name__)
_memory_sessions: dict[str, str] = {}


def _key(call_sid: str) -> str:
    return f"session:{call_sid}"


async def save_session(state: SessionState) -> None:
    payload = state.model_dump_json()
    if cache.redis_client is not None and cache.redis_available:
        await cache.redis_client.setex(
            _key(state.call_sid), settings.redis_session_ttl_seconds, payload
        )
        return
    if settings.is_production:
        raise RuntimeError("Redis is unavailable; refusing non-durable production session state")
    logger.warning("session_memory_fallback call_sid=%s", state.call_sid)
    _memory_sessions[state.call_sid] = payload


async def load_session(call_sid: str) -> SessionState | None:
    payload = None
    if cache.redis_client is not None and cache.redis_available:
        payload = await cache.redis_client.get(_key(call_sid))
    elif settings.is_production:
        raise RuntimeError("Redis is unavailable; refusing non-durable production session state")
    if payload is None:
        payload = _memory_sessions.get(call_sid)
    if not payload:
        return None
    state = SessionState.model_validate_json(payload)
    initialise_flags(state)
    return state


async def delete_session(call_sid: str) -> None:
    _memory_sessions.pop(call_sid, None)
    if cache.redis_client is not None and cache.redis_available:
        await cache.redis_client.delete(_key(call_sid))


async def create_session(call_sid: str, caller_phone: str) -> SessionState:
    state = SessionState(call_sid=call_sid, caller_phone=caller_phone)
    initialise_flags(state)
    await save_session(state)
    return state
