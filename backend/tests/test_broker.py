import pytest

from app.schemas.session import SessionState
from app.services.broker_service import generate_broker_reply


@pytest.mark.asyncio
async def test_broker_fallback_stays_in_character(monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "google_api_key", None)
    state = SessionState(call_sid="CA-broker-test")
    reply = await generate_broker_reply(state, "Do you have the title deed?")
    assert "lawyer" in reply.lower()
    for forbidden in ("red flag", "score", "training", "role-play"):
        assert forbidden not in reply.lower()
