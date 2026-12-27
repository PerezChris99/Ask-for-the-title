"""Retention cleanup for caller data and linked SMS delivery metadata."""
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select

from app.config import settings
from app.db import SessionLocal
from app.models import Call, SMSLog

logger = logging.getLogger(__name__)


async def delete_expired_call_data() -> int:
    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.call_retention_days)
    async with SessionLocal() as session:
        old_call_sids = select(Call.call_sid).where(Call.created_at < cutoff)
        sms_result = await session.execute(
            delete(SMSLog).where(SMSLog.call_sid.in_(old_call_sids))
        )
        call_result = await session.execute(delete(Call).where(Call.created_at < cutoff))
        await session.commit()
        deleted_calls = int(call_result.rowcount or 0)
        deleted_sms = int(sms_result.rowcount or 0)
        if deleted_calls or deleted_sms:
            logger.info(
                "retention_cleanup_complete calls=%s sms_records=%s retention_days=%s",
                deleted_calls,
                deleted_sms,
                settings.call_retention_days,
            )
        return deleted_calls


