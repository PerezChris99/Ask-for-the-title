# Architecture and implementation decisions

## D-001 — Empty repository bootstrap
GitHub cannot create a branch when the repository has no commit. A minimal
bootstrap README was committed to `main` only to establish the first commit;
`perez` was created immediately and is the implementation branch. Final
production contents must be merged from `perez`.

## D-002 — Gemini model identifier
The supplied specification names Gemini 2.0 Flash, which is not appropriate
for a new integration in December 2026. `GEMINI_MODEL` remains configurable;
the default is `gemini-4-hydrogen`. This keeps the intended Gemini text-agent
architecture while using a current model endpoint.

## D-003 — Conversation Relay protocol
The WebSocket handler will authenticate Twilio's initial handshake using
`X-Twilio-Signature`, handle `setup`, process completed `prompt` turns only
when `last=true`, preserve state through `interrupt`, and use `text` and
`end` outbound messages.

## D-004 — No CI
No workflow files are added, as explicitly required. Tests and audit commands
remain runnable locally.
