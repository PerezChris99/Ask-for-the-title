"""Pure ending decision logic; callers cannot be scored by the language model."""

from app.schemas.session import CallPhase, EndingCode, SessionState


def determine_ending(
    state: SessionState,
    *,
    explicit_walk_away: bool = False,
) -> EndingCode | None:
    """Return the first valid ending, or None while the scene should continue."""
    if state.ending is not None:
        return state.ending

    caught = state.flags_caught
    if caught >= 4:
        return EndingCode.CAUGHT_IT
    if explicit_walk_away:
        return EndingCode.WALKED_AWAY
    if 2 <= caught <= 3 and state.turns >= 6:
        return EndingCode.HALF_CAUGHT
    if caught <= 1 and state.agreed_to_pay:
        return EndingCode.SCAMMED
    return None


def lock_ending(state: SessionState, ending: EndingCode) -> bool:
    """Lock one ending exactly once and move the state to debrief."""
    if state.ending is not None:
        return False
    state.ending = ending
    state.phase = CallPhase.DEBRIEF
    return True
