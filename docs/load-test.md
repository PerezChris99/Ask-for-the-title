# Load-test plan

The repository script runs concurrent simulated Conversation Relay WebSocket
sessions. Its default target is 20 sessions and it reports first-reply
latencies, session completion and protocol failures. It is designed to expose
application concurrency problems during staging.

## What this script does not test

It is not 20 real PSTN calls through Twilio. It does not test carrier call
routing, real speech recognition quality, human voice timing or handset SMS
delivery. The script intentionally omits caller phone numbers, so it does not
send SMS. A successful result must not be described as a 20-call Twilio load
test.

## Run

Install the backend project and its development dependencies, configure a
staging URL, then run from the repository root:

```bash
python scripts/load-test.py --base-url https://STAGING_DOMAIN --concurrency 20
```

Run only against a non-production environment. The script refuses to execute
when APP_ENV=production. It uses synthetic CallSids and scripted prompts.

## Evidence required for capacity sign-off

For the protocol simulation, preserve the JSON output and the tested commit,
deployment URL, region, instance sizes, PostgreSQL/Redis plans, concurrency,
and timestamp. Review p50/p95/max first-reply latency and all session failures.

For actual production capacity, run a separate, authorised Twilio/PSTN load
test within account/provider limits. Capture p50, p95 and p99 voice turn
latency, dropped calls, reconnect outcomes, database pool waits, Redis errors,
SMS delivery results and provider throttling. Do not mark the target as passed
until those measurements exist.
