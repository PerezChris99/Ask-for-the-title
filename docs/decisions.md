# Architecture and implementation decisions

## D-001 — Empty repository bootstrap
GitHub cannot create a branch when the repository has no commit. A minimal
bootstrap README was committed to `main` only to establish the first commit;
`perez` was created immediately and is the implementation branch. Final
production contents must be merged from `perez`.

## D-002 — Gemini model identifier
The supplied specification names Gemini 2.0 Flash, which Google retired on
June 1, 2026. The implementation uses the configurable `GEMINI_MODEL` setting
and defaults to `gemini-3.8-flash`, a generally available model in Google's
current lifecycle table. Set another supported model ID in the environment
without changing application code.

## D-003 — Conversation Relay protocol
The WebSocket handler authenticates Twilio's initial handshake using
`X-Twilio-Signature`, handles `setup`, processes completed `prompt` turns only
when `last=true`, preserves state on interruption and reconnect, and uses
`text` and `end` outbound messages. `applicationReconnect=true` is enabled.

## D-004 — Data retention
Call, transcript, red-flag, ending and SMS ledger rows are deleted after the
configurable retention period (default 90 days). Redis active-call state has a
separate TTL.

## D-005 — No CI
No workflow files are added, as explicitly required. Tests and audit commands
remain runnable locally.
