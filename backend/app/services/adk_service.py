"""Google ADK adapter for bounded, single-turn Gemini text generation.

The application owns conversation state in Redis. ADK sessions are created for
one generation request and deleted in a finally block; they are not the source
of truth for a telephone conversation.
"""

import asyncio
import logging
from contextlib import aclosing
from typing import Any

from app.config import settings

logger = logging.getLogger(__name__)
_ADK_USER_ID = "ask-for-the-title"
_RUNNERS: dict[str, Any] = {}


def _get_runner(
    agent_name: str,
    instruction: str,
    temperature: float,
    max_output_tokens: int,
) -> Any:
    """Build and cache one ADK runner per fixed agent role."""
    cached = _RUNNERS.get(agent_name)
    if cached is not None:
        return cached
    if not settings.gemini_configured or settings.google_api_key is None:
        raise RuntimeError("GOOGLE_API_KEY is required to initialise Google ADK")

    # Keep ADK imports lazy so local deterministic fallbacks work without a key.
    from google.adk.agents import LlmAgent
    from google.adk.apps import App
    from google.adk.models import Gemini
    from google.adk.runners import InMemoryRunner
    from google.genai import types

    model = Gemini(
        model=settings.gemini_model,
        client_kwargs={"api_key": settings.google_api_key.get_secret_value()},
    )
    agent = LlmAgent(
        name=f"ask_for_title_{agent_name}",
        model=model,
        instruction=instruction,
        generate_content_config=types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        ),
    )
    app = App(name=f"ask_for_title_{agent_name}", root_agent=agent)
    runner = InMemoryRunner(app=app)
    _RUNNERS[agent_name] = runner
    return runner


async def run_agent_text(
    *,
    agent_name: str,
    instruction: str,
    input_text: str,
    temperature: float,
    max_output_tokens: int,
    timeout_seconds: float,
) -> str:
    """Run one ADK agent turn and return only its final, non-thought text."""
    from google.genai import types

    runner = _get_runner(agent_name, instruction, temperature, max_output_tokens)
    session = await runner.session_service.create_session(
        app_name=runner.app_name,
        user_id=_ADK_USER_ID,
    )

    async def collect_final_response() -> str:
        message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=input_text)],
        )
        async with aclosing(
            runner.run_async(
                user_id=_ADK_USER_ID,
                session_id=session.id,
                new_message=message,
            )
        ) as events:
            async for event in events:
                error_message = getattr(event, "error_message", None)
                if error_message:
                    raise RuntimeError(f"Google ADK agent failed: {error_message}")
                if not event.is_final_response():
                    continue
                content = getattr(event, "content", None)
                parts = getattr(content, "parts", None) or []
                response_text = "".join(
                    part.text
                    for part in parts
                    if getattr(part, "text", None) and not getattr(part, "thought", False)
                )
                return response_text.strip()
        return ""

    try:
        return await asyncio.wait_for(collect_final_response(), timeout=timeout_seconds)
    finally:
        try:
            await runner.session_service.delete_session(
                app_name=runner.app_name,
                user_id=_ADK_USER_ID,
                session_id=session.id,
            )
        except Exception:
            logger.exception("adk_session_cleanup_failed agent=%s", agent_name)


async def close_adk_runners() -> None:
    """Close cached ADK runners during FastAPI shutdown."""
    runners = tuple(_RUNNERS.values())
    _RUNNERS.clear()
    for runner in runners:
        try:
            await runner.close()
        except Exception:
            logger.exception("adk_runner_shutdown_failed")
