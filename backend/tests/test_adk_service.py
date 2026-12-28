"""Tests for the Google ADK execution boundary."""

import asyncio
from types import SimpleNamespace

import pytest
from pydantic import SecretStr

from app.config import settings
from app.services import adk_service


class FakeEvent:
    def __init__(self, *, final: bool, parts: list[object]):
        self._final = final
        self.content = SimpleNamespace(parts=parts)
        self.error_message = None

    def is_final_response(self) -> bool:
        return self._final


class FakePart:
    def __init__(self, text: str, thought: bool = False):
        self.text = text
        self.thought = thought


class FakeSessionService:
    def __init__(self):
        self.deleted: list[dict[str, str]] = []

    async def create_session(self, *, app_name: str, user_id: str):
        return SimpleNamespace(id="temporary-session")

    async def delete_session(self, **kwargs):
        self.deleted.append(kwargs)


class FakeRunner:
    app_name = "ask_for_title_test"

    def __init__(self, *, slow: bool = False):
        self.session_service = FakeSessionService()
        self.request = None
        self.slow = slow
        self.stream_closed = False

    def run_async(self, *, user_id: str, session_id: str, new_message):
        self.request = {
            "user_id": user_id,
            "session_id": session_id,
            "new_message": new_message,
        }

        async def stream():
            try:
                if self.slow:
                    await asyncio.sleep(0.1)
                else:
                    yield FakeEvent(final=False, parts=[FakePart("intermediate")])
                    yield FakeEvent(
                        final=True,
                        parts=[
                            FakePart("internal reasoning", thought=True),
                            FakePart("The Broker answer."),
                        ],
                    )
            finally:
                self.stream_closed = True

        return stream()


@pytest.mark.asyncio
async def test_adk_runner_returns_final_text_and_deletes_temporary_session(monkeypatch):
    runner = FakeRunner()
    monkeypatch.setattr(settings, "google_api_key", SecretStr("test-key"))
    monkeypatch.setattr(adk_service, "_get_runner", lambda *args: runner)

    response = await adk_service.run_agent_text(
        agent_name="broker",
        instruction="Stay in character.",
        input_text="Caller: Is the title available?",
        temperature=0.8,
        max_output_tokens=100,
        timeout_seconds=1.0,
    )

    assert response == "The Broker answer."
    assert runner.request["new_message"].parts[0].text == "Caller: Is the title available?"
    assert runner.session_service.deleted == [
        {
            "app_name": runner.app_name,
            "user_id": "ask-for-the-title",
            "session_id": "temporary-session",
        }
    ]
    assert runner.stream_closed is True


@pytest.mark.asyncio
async def test_adk_timeout_closes_stream_and_still_deletes_session(monkeypatch):
    runner = FakeRunner(slow=True)
    monkeypatch.setattr(settings, "google_api_key", SecretStr("test-key"))
    monkeypatch.setattr(adk_service, "_get_runner", lambda *args: runner)

    with pytest.raises(asyncio.TimeoutError):
        await adk_service.run_agent_text(
            agent_name="broker",
            instruction="Stay in character.",
            input_text="Caller: Hello.",
            temperature=0.8,
            max_output_tokens=100,
            timeout_seconds=0.01,
        )

    assert runner.stream_closed is True
    assert len(runner.session_service.deleted) == 1


@pytest.mark.asyncio
async def test_adk_runner_builds_with_explicit_api_key_and_closes(monkeypatch):
    from google.adk.runners import InMemoryRunner

    monkeypatch.setattr(settings, "google_api_key", SecretStr("test-key"))
    adk_service._RUNNERS.clear()

    runner = adk_service._get_runner(
        "broker",
        "You are a fictional character.",
        0.82,
        140,
    )

    assert isinstance(runner, InMemoryRunner)
    assert runner.app_name == "ask_for_title_broker"
    assert runner.app.root_agent.name == "ask_for_title_broker"

    await adk_service.close_adk_runners()
    assert adk_service._RUNNERS == {}
