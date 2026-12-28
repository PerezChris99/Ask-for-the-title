# Retention policy

The application stores call metadata, caller phone numbers, transcript turns,
red-flag evidence, debrief text and a related SMS delivery ledger.

Default retention is 90 days, configured using `CALL_RETENTION_DAYS`. The
period is counted from the call record's creation timestamp. Expired call rows
are deleted; foreign-key cascades delete linked turns, flags and ending
records, and the cleanup service deletes matching SMS ledger records.

The cleanup runs once during production startup and then every
`RETENTION_INTERVAL_HOURS` (default 24 hours). It can also be run manually
from the backend directory:

```bash
python scripts/cleanup_retention.py
```

Redis call state is separately subject to `REDIS_SESSION_TTL_SECONDS`.
Application deletion does not delete data retained by Twilio, Google or the
hosting provider. Those accounts need their own settings and contractual
retention review.

Before public rollout, the operator should confirm whether 90 days is
appropriate for the target audience and document a contact for deletion
requests.
