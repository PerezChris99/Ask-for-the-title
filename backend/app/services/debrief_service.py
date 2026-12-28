"""Out-of-character debrief agent; it runs only after an ending is locked."""

import logging
from pathlib import Path

from app.config import settings
from app.schemas.session import EndingCode, SessionState
from app.services.adk_service import run_agent_text
from app.services.flag_service import FLAG_DESCRIPTIONS, FLAG_LABELS

logger = logging.getLogger(__name__)
_PROMPT = (Path(__file__).resolve().parents[1] / "prompts" / "debrief.txt").read_text()


def build_debrief_summary(state: SessionState) -> str:
    caught = [FLAG_LABELS[code] for code, value in state.flags.items() if value and code in FLAG_LABELS]
    missed = [code for code, value in state.flags.items() if not value and code in FLAG_LABELS]
    missed_details = " | ".join(f"{FLAG_LABELS[code]}: {FLAG_DESCRIPTIONS[code]}" for code in missed)
    return (
        f"Ending: {state.ending.value if state.ending else 'UNLOCKED'}. "
        f"Caller checked: {', '.join(caught) or 'none'}. "
        f"Caller did not check: {', '.join(FLAG_LABELS[code] for code in missed) or 'none'}. "
        f"Explain these missed points: {missed_details}"
    )


def _fallback_debrief(state: SessionState) -> str:
    caught = [FLAG_LABELS[code] for code, value in state.flags.items() if value and code in FLAG_LABELS]
    missed = [code for code, value in state.flags.items() if not value and code in FLAG_DESCRIPTIONS]
    if state.ending == EndingCode.CAUGHT_IT:
        opening = "Good. You caught several important gaps. You slowed the conversation down and asked useful questions."
    elif state.ending == EndingCode.HALF_CAUGHT:
        opening = "You caught some important points. There are still a few checks to make."
    elif state.ending == EndingCode.SCAMMED:
        opening = "You were close to agreeing before checking enough details. That is why it helps to slow down."
    else:
        opening = "You walked away. That is also a good decision when something does not feel right."
    caught_text = ", ".join(caught) if caught else "none of the listed checks"
    missed_text = " ".join(FLAG_DESCRIPTIONS[code] for code in missed)
    return (
        f"{opening} You asked about: {caught_text}. "
        f"{missed_text} "
        "This was a fictional awareness exercise, not a real property assessment. "
        "Ask for the title first. Then the survey. Then the seller's ID."
    )


def _unsafe_debrief(text: str) -> bool:
    lowered = text.casefold()
    forbidden = (
        "guaranteed fraud",
        "this title is genuine",
        "the title is valid",
        "you should pay",
        "send the money",
        "this is legal advice",
    )
    return any(phrase in lowered for phrase in forbidden)


async def generate_debrief(state: SessionState) -> str:
    if state.ending is None:
        raise ValueError("Debrief cannot run until an ending has been locked")
    if not settings.gemini_configured:
        return _fallback_debrief(state)
    try:
        text = await run_agent_text(
            agent_name="debrief",
            instruction=_PROMPT,
            input_text=build_debrief_summary(state),
            temperature=0.3,
            max_output_tokens=260,
            timeout_seconds=max(settings.gemini_timeout_seconds, 1.5),
        )
        if not text or _unsafe_debrief(text):
            raise RuntimeError("Gemini returned an empty or unsafe debrief")
        closing = "Ask for the title first. Then the survey. Then the seller's ID."
        if closing.lower() not in text.lower():
            text = f"{text.rstrip()} {closing}"
        return text[:1800]
    except Exception:
        logger.exception("debrief_generation_failed call_sid=%s", state.call_sid)
        return _fallback_debrief(state)
