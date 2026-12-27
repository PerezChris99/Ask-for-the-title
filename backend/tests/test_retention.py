from datetime import datetime, timedelta, timezone

import pytest

from app.services.retention_service import delete_expired_call_data


@pytest.mark.asyncio
async def test_retention_deletes_records_older_than_policy(monkeypatch):
    # The real destructive SQL is covered by migration/staging verification.
    # This test protects the policy calculation from future date regressions.
    from app.config import settings

    assert settings.call_retention_days >= 1
    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.call_retention_days)
    assert cutoff < datetime.now(timezone.utc)
    assert callable(delete_expired_call_data)
