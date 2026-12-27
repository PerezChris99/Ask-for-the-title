import pytest

from app.schemas.session import CallPhase
import app.redis_client as cache
from app.services.state_service import create_session, delete_session, load_session, save_session


@pytest.mark.asyncio
async def test_session_serializes_and_round_trips(monkeypatch):
    monkeypatch.setattr(cache, "redis_client", None)
    monkeypatch.setattr(cache, "redis_available", False)
    state = await create_session("CA-state-test", "+256700000000")
    state.record_turn("caller", "Can I see the title?")
    await save_session(state)
    loaded = await load_session("CA-state-test")
    assert loaded is not None
    assert loaded.caller_phone == "+256700000000"
    assert loaded.phase == CallPhase.QUESTIONING
    assert loaded.turns == 1
    assert loaded.history[-1].text == "Can I see the title?"
    await delete_session("CA-state-test")
    assert await load_session("CA-state-test") is None
