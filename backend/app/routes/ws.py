"""Twilio Conversation Relay WebSocket and call state orchestration."""

import asyncio
import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.config import settings
from app.middleware.rate_limit import allow_request
from app.middleware.twilio_signature import validate_websocket_handshake
from app.schemas.session import CallPhase, EndingCode, SessionState
from app.services.broker_service import generate_broker_reply
from app.services.call_log_service import (
    ensure_call_record,
    persist_ending,
    persist_flags,
    persist_turn,
)
from app.services.classify_service import is_agreement_to_pay, is_walk_away
from app.services.debrief_service import generate_debrief
from app.services.ending_service import determine_ending, lock_ending
from app.services.flag_service import (
    apply_caller_utterance,
    initialise_flags,
    record_broker_excuse,
)
from app.services.sms_service import send_checklist_sms
from app.services.state_service import create_session, delete_session, load_session, save_session

logger = logging.getLogger(__name__)
router = APIRouter(tags=["twilio"])


async def _complete_locked_ending(
    state: SessionState,
    websocket: WebSocket | None = None,
) -> asyncio.Task | None:
    """Deliver the debrief and checklist after the ending is locked."""
    if state.ending is None:
        return None

    if state.debrief_text is None:
        state.debrief_text = await generate_debrief(state)
        state.record_turn("debrief", state.debrief_text)
        await persist_turn(state, "debrief", state.debrief_text)
    await persist_flags(state)
    await persist_ending(state)
    await save_session(state)

    debrief_url = f"{settings.public_base_url}/debrief?ending={state.ending.value}"
    try:
        sms_submitted = await send_checklist_sms(state, debrief_url)
    except Exception:
        # A messaging provider or delivery-ledger failure must not cut off the
        # caller's voice debrief. The SMS service records ambiguous sends as
        # unknown so the message is not blindly retried on reconnect.
        logger.exception("sms_send_failed_continuing_debrief call_sid=%s", state.call_sid)
        sms_submitted = False
    state.sms_sent = sms_submitted
    await persist_ending(state)
    await save_session(state)

    if websocket is None:
        state.phase = CallPhase.ENDED
        await save_session(state)
        return None

    try:
        # Broker and debrief are sent as ordered, non-preemptible text messages.
        # Relay queues the second message after the first finishes playing.
        await websocket.send_json(
            {
                "type": "text",
                "token": state.debrief_text,
                "last": True,
                "interruptible": False,
                "preemptible": False,
            }
        )
    except Exception:
        logger.info("relay_debrief_send_failed call_sid=%s", state.call_sid)
        state.phase = CallPhase.DEBRIEF
        await save_session(state)
        return None

    async def end_after_playback() -> None:
        word_count = len(state.debrief_text.split()) if state.debrief_text else 0
        playback_seconds = max(5.0, word_count / 2.3 + 3.0)
        playback_seconds = min(90.0, playback_seconds)
        try:
            await asyncio.sleep(playback_seconds)
            await websocket.send_json(
                {
                    "type": "end",
                    "handoffData": json.dumps({"ending": state.ending.value, "smsSubmitted": sms_submitted}),
                }
            )
            state.phase = CallPhase.ENDED
        except Exception:
            logger.info("relay_end_send_failed call_sid=%s", state.call_sid)
            # Keep state recoverable; Twilio may reconnect and replay the debrief.
            state.phase = CallPhase.DEBRIEF
        await save_session(state)

    return asyncio.create_task(end_after_playback())


async def _finish_session(
    state: SessionState,
    *,
    ending: EndingCode,
    websocket: WebSocket | None = None,
) -> asyncio.Task | None:
    if not lock_ending(state, ending):
        return None
    await save_session(state)
    return await _complete_locked_ending(state, websocket)


def _ending_for_interrupted_call(state: SessionState) -> EndingCode:
    return determine_ending(state) or EndingCode.WALKED_AWAY


async def _preserve_locked_debrief_on_disconnect(
    state: SessionState,
    ending_task: asyncio.Task | None,
) -> None:
    """Keep a locked debrief recoverable if Relay reconnects before playback ends."""
    if ending_task is not None and not ending_task.done():
        ending_task.cancel()
        state.phase = CallPhase.DEBRIEF
    elif state.phase != CallPhase.ENDED:
        state.phase = CallPhase.DEBRIEF
    await save_session(state)


@router.websocket("/ws")
async def conversation_relay(websocket: WebSocket) -> None:
    client_ip = websocket.client.host if websocket.client else "unknown"
    if not await allow_request(f"ws:{client_ip}", limit=60):
        await websocket.close(code=1013, reason="Rate limit exceeded")
        return
    if not validate_websocket_handshake(websocket):
        await websocket.close(code=1008, reason="Invalid Twilio signature")
        return

    await websocket.accept()
    state: SessionState | None = None
    call_sid: str | None = None
    ending_task: asyncio.Task | None = None

    try:
        while True:
            try:
                raw = await asyncio.wait_for(websocket.receive_text(), timeout=0.5)
            except TimeoutError:
                if ending_task and ending_task.done():
                    await ending_task
                    break
                continue

            try:
                message = json.loads(raw)
            except json.JSONDecodeError:
                logger.warning("relay_invalid_json")
                continue

            message_type = message.get("type")
            if message_type == "setup":
                call_sid = str(message.get("callSid") or "")
                if not call_sid:
                    await websocket.close(code=1008, reason="Missing call SID")
                    return
                caller_phone = str(message.get("from") or "")
                state = await load_session(call_sid)
                if state is None:
                    state = await create_session(call_sid, caller_phone)
                elif caller_phone and not state.caller_phone:
                    state.caller_phone = caller_phone
                initialise_flags(state)
                await ensure_call_record(state)
                await save_session(state)
                logger.info(
                    "relay_setup call_sid=%s reconnect=%s",
                    call_sid,
                    message.get("connectionType") == "reconnect",
                )
                if state.ending is not None and state.phase == CallPhase.DEBRIEF:
                    ending_task = await _complete_locked_ending(state, websocket)
                continue

            if message_type == "interrupt":
                if state:
                    logger.info(
                        "relay_interrupt call_sid=%s duration_ms=%s",
                        state.call_sid,
                        message.get("durationUntilInterruptMs"),
                    )
                continue

            if message_type == "error":
                logger.warning(
                    "relay_error call_sid=%s description=%s",
                    call_sid or "unknown",
                    str(message.get("description", ""))[:180],
                )
                continue

            if message_type != "prompt" or not state:
                continue
            if message.get("last") is not True or state.ending is not None:
                continue

            caller_text = str(message.get("voicePrompt") or "").strip()
            if not caller_text:
                continue
            caller_text = caller_text[:1000]
            state.record_turn("caller", caller_text)
            newly_caught = apply_caller_utterance(state, caller_text)
            if is_agreement_to_pay(caller_text):
                state.agreed_to_pay = True
            walking_away = is_walk_away(caller_text)
            if state.turns >= 6:
                state.phase = CallPhase.DECISION
            await persist_turn(state, "caller", caller_text)
            await persist_flags(state)
            await save_session(state)

            ending = determine_ending(state, explicit_walk_away=walking_away)
            if ending == EndingCode.WALKED_AWAY:
                ending_task = await _finish_session(
                    state,
                    ending=EndingCode.WALKED_AWAY,
                    websocket=websocket,
                )
                continue

            reply = await generate_broker_reply(state, caller_text)
            state.record_turn("broker", reply)
            record_broker_excuse(state, reply, newly_caught)
            await save_session(state)
            await websocket.send_json(
                {
                    "type": "text",
                    "token": reply,
                    "last": True,
                    "interruptible": True,
                    "preemptible": False,
                }
            )
            await persist_turn(state, "broker", reply)
            await persist_flags(state)

            if ending is not None:
                # Queue the debrief after the Broker's non-preemptible speech.
                ending_task = await _finish_session(
                    state,
                    ending=ending,
                    websocket=websocket,
                )

    except WebSocketDisconnect:
        if state and state.ending is None:
            await _finish_session(
                state,
                ending=_ending_for_interrupted_call(state),
            )
        elif state:
            await _preserve_locked_debrief_on_disconnect(state, ending_task)
    except Exception:
        logger.exception("relay_session_failed call_sid=%s", call_sid or "unknown")
        if state and state.ending is None:
            try:
                await _finish_session(
                    state,
                    ending=_ending_for_interrupted_call(state),
                )
            except Exception:
                logger.exception("relay_recovery_failed call_sid=%s", state.call_sid)
        elif state and state.ending is not None:
            state.phase = CallPhase.DEBRIEF
            try:
                await save_session(state)
            except Exception:
                logger.exception("relay_debrief_state_save_failed call_sid=%s", state.call_sid)
        try:
            await websocket.close(code=1011, reason="Session recovery")
        except Exception:
            pass
    finally:
        if ending_task and not ending_task.done():
            try:
                await ending_task
            except asyncio.CancelledError:
                pass
            except Exception:
                logger.exception("relay_ending_task_failed call_sid=%s", call_sid or "unknown")
        if state and state.phase == CallPhase.ENDED:
            await delete_session(state.call_sid)
