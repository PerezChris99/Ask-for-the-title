"""Signed Twilio Messaging status callbacks."""

from fastapi import APIRouter, Request, Response
from sqlalchemy import select

from app.db import SessionLocal
from app.middleware.twilio_signature import validate_http_request
from app.models import SMSLog

router = APIRouter(prefix="/twilio/sms", tags=["twilio"])


@router.post("/status")
async def sms_status(request: Request) -> Response:
    form = await request.form()
    if not await validate_http_request(request, form):
        return Response("Invalid Twilio signature", status_code=403, media_type="text/plain")

    message_sid = str(form.get("MessageSid") or "")
    message_status = str(form.get("MessageStatus") or "").lower()
    allowed_statuses = {
        "accepted",
        "queued",
        "sending",
        "sent",
        "delivered",
        "undelivered",
        "failed",
        "read",
        "canceled",
    }
    if not message_sid or message_status not in allowed_statuses:
        return Response("Invalid callback payload", status_code=400, media_type="text/plain")

    async with SessionLocal() as session:
        record = await session.scalar(select(SMSLog).where(SMSLog.twilio_sid == message_sid))
        if record:
            record.status = message_status
            await session.commit()
    return Response(status_code=204)
