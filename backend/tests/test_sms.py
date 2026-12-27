from app.schemas.session import EndingCode, SessionState
from app.services.sms_service import build_checklist_sms


def test_sms_contains_ending_human_labels_and_url():
    state = SessionState(
        call_sid="CA-sms-test",
        ending=EndingCode.HALF_CAUGHT,
        flags={"NO_TITLE_IN_HAND": True, "NO_SURVEY": False},
    )
    text = build_checklist_sms(state, "https://example.com/debrief?ending=HALF_CAUGHT")
    assert "Half Caught" in text
    assert "title document" in text
    assert "survey plan and boundaries" in text
    assert "NO_TITLE_IN_HAND" not in text
    assert "https://example.com/debrief" in text
