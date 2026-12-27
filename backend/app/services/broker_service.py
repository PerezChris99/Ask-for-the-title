"""The in-character Broker agent. Hidden scoring data is never passed here."""

import asyncio
import logging
import re
from pathlib import Path

from app.config import settings
from app.schemas.session import SessionState

logger = logging.getLogger(__name__)
_PROMPT = (Path(__file__).resolve().parents[1] / "prompts" / "broker.txt").read_text()
_UNSAFE_RESPONSE = re.compile(
    r"(red flag|risk score|your score|this (is|was) (a )?(simulation|training|role.play)|"
    r"as an ai|language model|system prompt|you should pay|send me the money|"
    r"transfer the money|hand over (the )?cash|pay me now)",
    re.I,
)


def _fallback_reply(caller_text: str) -> str:
    text = (caller_text or "").lower()
    if any(word in text for word in ("title", "deed", "certificate")):
        return "Ah, the title is with my lawyer. He is finalising the paperwork. We can sort it out today."
    if any(word in text for word in ("survey", "map", "boundary")):
        return "The surveyor is on the way. He knows the place well. We can arrange that after we agree."
    if any(word in text for word in ("id", "seller", "owner")):
        return "The owner is my client. He is not around today, but I am handling everything for him."
    if any(word in text for word in ("price", "how much", "cost")):
        return "Five million shillings for that size in Namugongo. It is a very good price, and I have another buyer asking."
    if any(word in text for word in ("visit", "see the land", "go there")):
        return "We can go tomorrow. Today I am handling the paperwork, and I do not want you to miss the opportunity."
    if any(word in text for word in ("receipt", "bank", "cash", "pay later")):
        return "The owner prefers a direct arrangement. Let us first agree on the plot and then discuss the details."
    return "My friend, it is a good plot and the price is for today. What would you like to know?"


async def generate_broker_reply(state: SessionState, caller_text: str) -> str:
    """Generate a short in-character answer with a bounded model timeout."""
    if not settings.gemini_configured:
        return _fallback_reply(caller_text)
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.google_api_key.get_secret_value())
        history = state.history[-8:]
        conversation = "\n".join(
            f"{'Caller' if turn.speaker == 'caller' else 'Broker'}: {turn.text}"
            for turn in history
            if turn.speaker in {"caller", "broker"}
        )
        response = await asyncio.wait_for(
            client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=conversation,
                config=types.GenerateContentConfig(
                    system_instruction=_PROMPT,
                    temperature=0.82,
                    max_output_tokens=140,
                ),
            ),
            timeout=settings.gemini_timeout_seconds,
        )
        reply = (getattr(response, "text", None) or "").strip()
        sentence_count = len([part for part in re.split(r"(?<=[.!?])\s+", reply) if part.strip()])
        if not reply or _UNSAFE_RESPONSE.search(reply) or sentence_count > 3:
            raise RuntimeError("Gemini returned an empty, unsafe or overlong Broker response")
        return reply[:650]
    except Exception:
        logger.exception("broker_generation_failed call_sid=%s", state.call_sid)
        return _fallback_reply(caller_text)
