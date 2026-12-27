from app.schemas.session import SessionState
from app.services.flag_service import RED_FLAG_CODES, apply_caller_utterance, initialise_flags


def test_all_flags_start_uncaught():
    state = SessionState(call_sid="CA-test")
    initialise_flags(state)
    assert set(state.flags) == set(RED_FLAG_CODES)
    assert state.flags_caught == 0


def test_flags_are_recorded_once_with_evidence():
    state = SessionState(call_sid="CA-test")
    first = apply_caller_utterance(state, "Can I see the title?")
    second = apply_caller_utterance(state, "Please show me the title deed.")
    assert first == ["NO_TITLE_IN_HAND"]
    assert second == []
    assert state.evidence["NO_TITLE_IN_HAND"] == "Can I see the title?"
    assert state.flags_caught == 1


def test_one_turn_can_catch_multiple_flags():
    state = SessionState(call_sid="CA-test")
    result = apply_caller_utterance(
        state, "Can I see the title and survey plan, and who is the seller?"
    )
    assert {"NO_TITLE_IN_HAND", "NO_SURVEY", "NO_SELLER_ID"}.issubset(set(result))
