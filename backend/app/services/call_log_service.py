"""Durable persistence for call sessions, turns, red flags and endings."""
import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.db import SessionLocal
from app.models import Call, CallTurn, Ending, RedFlagRecord
from app.schemas.session import SessionState

logger = logging.getLogger(__name__)


async def ensure_call_record(state: SessionState) -> int | None:
    try:
        async with SessionLocal() as session:
            existing = await session.scalar(select(Call).where(Call.call_sid == state.call_sid))
            if existing:
                return existing.id
            record = Call(call_sid=state.call_sid, caller_phone=state.caller_phone)
            session.add(record)
            await session.commit()
            await session.refresh(record)
            return record.id
    except IntegrityError:
        try:
            async with SessionLocal() as session:
                existing = await session.scalar(
                    select(Call).where(Call.call_sid == state.call_sid)
                )
                return existing.id if existing else None
        except Exception:
            logger.exception("call_record_recovery_failed call_sid=%s", state.call_sid)
            if settings.is_production:
                raise
            return None
    except Exception:
        logger.exception("call_record_create_failed call_sid=%s", state.call_sid)
        if settings.is_production:
            raise
        return None


async def persist_turn(state: SessionState, speaker: str, text: str) -> None:
    call_id = await ensure_call_record(state)
    if call_id is None:
        if settings.is_production:
            raise RuntimeError("Unable to create durable call record")
        return
    try:
        async with SessionLocal() as session:
            session.add(
                CallTurn(
                    call_id=call_id,
                    turn_number=state.turns,
                    speaker=speaker,
                    text=text[:4000],
                )
            )
            call = await session.get(Call, call_id)
            if call:
                call.turns = state.turns
            await session.commit()
    except Exception:
        logger.exception("turn_persist_failed call_sid=%s", state.call_sid)
        if settings.is_production:
            raise


async def persist_flags(state: SessionState) -> None:
    call_id = await ensure_call_record(state)
    if call_id is None:
        if settings.is_production:
            raise RuntimeError("Unable to create durable call record")
        return
    try:
        async with SessionLocal() as session:
            existing_records = (
                await session.scalars(
                    select(RedFlagRecord).where(RedFlagRecord.call_id == call_id)
                )
            ).all()
            by_code = {record.code: record for record in existing_records}
            for code, caught in state.flags.items():
                values = {
                    "caught": caught,
                    "evidence": state.evidence.get(code),
                    "broker_excuse": state.broker_excuses.get(code),
                }
                record = by_code.get(code)
                if record is None:
                    session.add(RedFlagRecord(call_id=call_id, code=code, **values))
                else:
                    for key, value in values.items():
                        setattr(record, key, value)
            call = await session.get(Call, call_id)
            if call:
                call.flags_caught = state.flags_caught
            await session.commit()
    except Exception:
        logger.exception("flags_persist_failed call_sid=%s", state.call_sid)
        if settings.is_production:
            raise


async def persist_ending(state: SessionState) -> None:
    if state.ending is None:
        return
    call_id = await ensure_call_record(state)
    if call_id is None:
        if settings.is_production:
            raise RuntimeError("Unable to create durable call record")
        return
    try:
        async with SessionLocal() as session:
            call = await session.get(Call, call_id)
            if call:
                call.ending = state.ending.value
                call.flags_caught = state.flags_caught
                call.duration_ms = max(
                    0,
                    int((datetime.now(timezone.utc) - state.started_at).total_seconds() * 1000),
                )
            existing = await session.scalar(select(Ending).where(Ending.call_id == call_id))
            if existing is None:
                session.add(
                    Ending(
                        call_id=call_id,
                        ending=state.ending.value,
                        debrief_text=state.debrief_text or "",
                        sms_sent=state.sms_sent,
                    )
                )
            else:
                existing.debrief_text = state.debrief_text or existing.debrief_text
                existing.sms_sent = state.sms_sent or existing.sms_sent
            await session.commit()
    except Exception:
        logger.exception("ending_persist_failed call_sid=%s", state.call_sid)
        if settings.is_production:
            raise
