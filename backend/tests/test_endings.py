from app.schemas.session import EndingCode, SessionState
from app.services.ending_service import determine_ending, lock_ending
from app.services.flag_service import initialise_flags


def state_with_flags(count: int, turns: int = 1, agreed: bool = False):
    state = SessionState(call_sid="CA-test", turns=turns, agreed_to_pay=agreed)
    initialise_flags(state)
    for code in list(state.flags)[:count]:
        state.flags[code] = True
    return state


def test_caught_it_at_four_or_more_flags():
    assert determine_ending(state_with_flags(4)) == EndingCode.CAUGHT_IT
    assert determine_ending(state_with_flags(8)) == EndingCode.CAUGHT_IT


def test_half_caught_after_six_completed_turns():
    assert determine_ending(state_with_flags(2, turns=5)) is None
    assert determine_ending(state_with_flags(2, turns=6)) == EndingCode.HALF_CAUGHT
    assert determine_ending(state_with_flags(3, turns=6)) == EndingCode.HALF_CAUGHT


def test_scammed_only_when_agreed_and_zero_or_one_flag():
    assert determine_ending(state_with_flags(0, agreed=True)) == EndingCode.SCAMMED
    assert determine_ending(state_with_flags(1, agreed=True)) == EndingCode.SCAMMED
    assert determine_ending(state_with_flags(2, turns=6, agreed=True)) == EndingCode.HALF_CAUGHT


def test_walked_away_and_lock_is_one_time():
    state = state_with_flags(0)
    assert determine_ending(state, explicit_walk_away=True) == EndingCode.WALKED_AWAY
    assert lock_ending(state, EndingCode.WALKED_AWAY) is True
    assert lock_ending(state, EndingCode.CAUGHT_IT) is False
    assert determine_ending(state) == EndingCode.WALKED_AWAY
