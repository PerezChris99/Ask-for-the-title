import pytest
from fastapi.testclient import TestClient

import app.routes.ws as ws_route
from app.main import app
from app.schemas.session import CallPhase, EndingCode, SessionState
from app.services.flag_service import initialise_flags


def test_relay_ignores_partial_prompts_and_preserves_state_on_interrupt(monkeypatch):
    states = {}

    async def allow_request(*args, **kwargs):
        return True

    def validate_handshake(_websocket):
        return True

    async def create_session(call_sid, caller_phone):
        state = SessionState(call_sid=call_sid, caller_phone=caller_phone)
        initialise_flags(state)
        states[call_sid] = state
        return state

    async def load_session(call_sid):
        return states.get(call_sid)

    async def save_session(state):
        states[state.call_sid] = state

    async def no_op(*args, **kwargs):
        return None

    async def fake_reply(state, caller_text):
        return f"Broker reply to: {caller_text}"

    async def fake_finish(state, *, ending, websocket=None):
        state.ending = ending
        state.phase = CallPhase.ENDED
        return None

    monkeypatch.setattr(ws_route, "allow_request", allow_request)
    monkeypatch.setattr(ws_route, "validate_websocket_handshake", validate_handshake)
    monkeypatch.setattr(ws_route, "create_session", create_session)
    monkeypatch.setattr(ws_route, "load_session", load_session)
    monkeypatch.setattr(ws_route, "save_session", save_session)
    monkeypatch.setattr(ws_route, "delete_session", no_op)
    monkeypatch.setattr(ws_route, "ensure_call_record", no_op)
    monkeypatch.setattr(ws_route, "persist_turn", no_op)
    monkeypatch.setattr(ws_route, "persist_flags", no_op)
    monkeypatch.setattr(ws_route, "generate_broker_reply", fake_reply)
    monkeypatch.setattr(ws_route, "_finish_session", fake_finish)

    with TestClient(app) as client:
        with client.websocket_connect("/ws") as socket:
            socket.send_json(
                {
                    "type": "setup",
                    "callSid": "CA-relay-test",
                    "from": "+256700000001",
                }
            )
            socket.send_json(
                {
                    "type": "prompt",
                    "voicePrompt": "This partial transcript asks for the title.",
                    "last": False,
                }
            )
            socket.send_json({"type": "interrupt", "durationUntilInterruptMs": 420})
            socket.send_json(
                {
                    "type": "prompt",
                    "voicePrompt": "Can I inspect the survey plan?",
                    "last": True,
                }
            )
            first_reply = socket.receive_json()
            assert first_reply["type"] == "text"
            assert "survey plan" in first_reply["token"]

            socket.send_json({"type": "interrupt", "durationUntilInterruptMs": 300})
            socket.send_json(
                {
                    "type": "prompt",
                    "voicePrompt": "Who is the seller?",
                    "last": True,
                }
            )
            second_reply = socket.receive_json()
            assert second_reply["type"] == "text"
            assert "seller" in second_reply["token"]

            # Inspect state before the test client closes the socket. A real
            # disconnect is deliberately treated as WALKED_AWAY by the app.
            state = states["CA-relay-test"]
            assert state.turns == 2
            assert state.phase == CallPhase.QUESTIONING
            assert state.flags["NO_SURVEY"] is True
            assert state.flags["NO_SELLER_ID"] is True
            assert "This partial transcript" not in str(state.model_dump())

    assert state.phase == CallPhase.ENDED
    assert state.ending == EndingCode.WALKED_AWAY


@pytest.mark.asyncio
async def test_sms_failure_does_not_abort_locked_voice_debrief(monkeypatch):
    state = SessionState(
        call_sid="CA-sms-failure-test",
        ending=EndingCode.CAUGHT_IT,
        debrief_text="You caught the warning signs. Ask for the title first.",
        phase=CallPhase.DEBRIEF,
    )

    async def no_op(*args, **kwargs):
        return None

    async def fail_sms(*args, **kwargs):
        raise RuntimeError("Twilio is unavailable")

    sent_messages = []

    class FakeWebSocket:
        async def send_json(self, message):
            sent_messages.append(message)

    async def no_sleep(_seconds):
        return None

    monkeypatch.setattr(ws_route.asyncio, "sleep", no_sleep)
    monkeypatch.setattr(ws_route, "persist_flags", no_op)
    monkeypatch.setattr(ws_route, "persist_ending", no_op)
    monkeypatch.setattr(ws_route, "save_session", no_op)
    monkeypatch.setattr(ws_route, "send_checklist_sms", fail_sms)

    ending_task = await ws_route._complete_locked_ending(state, websocket=FakeWebSocket())
    assert ending_task is not None
    assert sent_messages[0]["type"] == "text"
    assert "You caught the warning signs" in sent_messages[0]["token"]
    await ending_task
    assert sent_messages[-1]["type"] == "end"
    assert state.phase == CallPhase.ENDED
    assert state.sms_sent is False



@pytest.mark.asyncio
async def test_locked_debrief_is_preserved_when_relay_disconnects_before_playback(monkeypatch):
    state = SessionState(
        call_sid="CA-reconnect-debrief",
        ending=EndingCode.CAUGHT_IT,
        debrief_text="You caught the warning signs. Ask for the title first.",
        phase=CallPhase.DEBRIEF,
    )
    saved = []

    async def fake_save(session):
        saved.append(session.model_copy(deep=True))

    monkeypatch.setattr(ws_route, "save_session", fake_save)

    async def wait_for_playback():
        await ws_route.asyncio.Event().wait()

    ending_task = ws_route.asyncio.create_task(wait_for_playback())
    await ws_route.asyncio.sleep(0)

    await ws_route._preserve_locked_debrief_on_disconnect(state, ending_task)

    with pytest.raises(ws_route.asyncio.CancelledError):
        await ending_task

    assert state.phase == CallPhase.DEBRIEF
    assert saved[-1].ending == EndingCode.CAUGHT_IT
    assert saved[-1].debrief_text == state.debrief_text
    assert saved[-1].phase == CallPhase.DEBRIEF


@pytest.mark.asyncio
async def test_completed_call_remains_ended_after_websocket_disconnect(monkeypatch):
    state = SessionState(
        call_sid="CA-completed-call",
        ending=EndingCode.CAUGHT_IT,
        debrief_text="Debrief complete.",
        phase=CallPhase.ENDED,
    )
    saved = []

    async def fake_save(session):
        saved.append(session.model_copy(deep=True))

    monkeypatch.setattr(ws_route, "save_session", fake_save)

    await ws_route._preserve_locked_debrief_on_disconnect(state, None)

    assert state.phase == CallPhase.ENDED
    assert saved[-1].phase == CallPhase.ENDED
