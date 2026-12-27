"""Idempotent SMS checklist delivery with provider status callbacks."""
import asyncio
import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.db import SessionLocal
from app.models import SMSLog
from app.schemas.session import SessionState
from app.services.flag_service import FLAG_LABELS

logger = logging.getLogger(__name__)


def build_checklist_sms(state: SessionState, debrief_url: str) -> str:
    caught = [FLAG_LABELS[code] for code, value in state.flags.items() if value and code in FLAG_LABELS]
    missed = [FLAG_LABELS[code] for code, value in state.flags.items() if not value and code in FLAG_LABELS]
    ending = state.ending.value if state.ending else "WALKED_AWAY"
    return (
        f"Ask for the Title — {ending.replace('_', ' ').title()}. "
        f"You checked: {', '.join(caught) or 'none'}. "
        f"Still check: {', '.join(missed) or 'none'}. "
        f"Checklist: {debrief_url}"
    )[:1500]


async def send_checklist_sms(state: SessionState, debrief_url: str) -> bool:
    """Reserve one call/ending key; unknown outcomes are never replayed blindly."""
    if state.ending is None or not state.caller_phone:
        return False
    if not settings.twilio_configured:
        logger.warning("sms_not_configured call_sid=%s", state.call_sid)
        return False

    body = build_checklist_sms(state, debrief_url)
    try:
        async with SessionLocal() as session:
            existing = await session.scalar(
                select(SMSLog).where(
                    SMSLog.call_sid == state.call_sid,
                    SMSLog.ending == state.ending.value,
                )
            )
            if existing and existing.status in {
                "accepted", "queued", "sending", "sent", "delivered", "pending", "unknown"
            }:
                return existing.status in {
                    "accepted", "queued", "sending", "sent", "delivered"
                }
            if existing:
                existing.status = "pending"
                existing.body = body
                existing.to_phone = state.caller_phone
                log_record = existing
            else:
                log_record = SMSLog(
                    call_sid=state.call_sid,
                    ending=state.ending.value,
                    to_phone=state.caller_phone,
                    body=body,
                    status="pending",
                )
                session.add(log_record)
            await session.commit()
            await session.refresh(log_record)
    except IntegrityError:
        logger.info("sms_duplicate_reservation call_sid=%s", state.call_sid)
        return False
    except Exception:
        logger.exception("sms_ledger_reservation_failed call_sid=%s", state.call_sid)
        if settings.is_production:
            raise
        return False

    try:
        from twilio.rest import Client

        client = Client(
            settings.twilio_account_sid,
            settings.twilio_auth_token.get_secret_value(),
        )
        message = await asyncio.to_thread(
            client.messages.create,
            to=state.caller_phone,
            from_=settings.twilio_phone_number,
            body=body,
            status_callback=f"{settings.public_base_url}/twilio/sms/status",
        )
        async with SessionLocal() as session:
            row = await session.scalar(
                select(SMSLog).where(
                    SMSLog.call_sid == state.call_sid,
                    SMSLog.ending == state.ending.value,
                )
            )
            if row:
                row.status = str(message.status or "queued").lower()[:16]
                row.twilio_sid = message.sid
                await session.commit()
        state.sms_sent = True
        return True
    except Exception:
        logger.exception("sms_delivery_result_unknown call_sid=%s", state.call_sid)
        try:
            async with SessionLocal() as session:
                row = await session.scalar(
                    select(SMSLog).where(
                        SMSLog.call_sid == state.call_sid,
                        SMSLog.ending == state.ending.value,
                    )
                )
                if row:
                    row.status = "unknown"
                    await session.commit()
        except Exception:
            logger.exception("sms_result_record_failed call_sid=%s", state.call_sid)
        if settings.is_production:
            raise
        return False
