import pytest

from app.schemas.session import EndingCode, SessionState
from app.services.debrief_service import generate_debrief


@pytest.mark.asyncio
async def test_debrief_is_rejected_before_ending():
    state = SessionState(call_sid="CA-debrief-test")
    with pytest.raises(ValueError):
        await generate_debrief(state)


@pytest.mark.asyncio
async def test_debrief_fallback_uses_locked_ending(monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "google_api_key", None)
    state = SessionState(call_sid="CA-debrief-test", ending=EndingCode.HALF_CAUGHT)
    state.flags = {"NO_TITLE_IN_HAND": True, "NO_SURVEY": True, "NO_SELLER_ID": False}
    text = await generate_debrief(state)
    assert "You caught some" in text
    assert "seller" in text.lower()
    assert text.endswith("Ask for the title first. Then the survey. Then the seller's ID.")
