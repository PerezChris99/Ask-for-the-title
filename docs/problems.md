# Problems discovered

This log records the findings discovered while building the empty repository.
"Resolved in code" is not a claim that the system has passed an external
production test.

| ID | Severity | Finding | Root cause | Fix | Re-audit status |
|---|---|---|---|---|---|
| P1-001 | P1 | Empty repository required a first commit before GitHub could create another branch. | The repository had no commit/ref. | One minimal bootstrap commit established `main`; `perez` was created immediately and is the implementation branch. | Branch creation verified. |
| P1-002 | P1 | Redis status imports could remain stuck at their initial boolean value. | Importing a module-level boolean copies its current binding into the importing module. | State, readiness and rate-limit code now read the live Redis module attributes. | Corrected; needs runtime verification against Redis. |
| P1-003 | P1 | Twilio Conversation Relay had no application reconnection setting. | The TwiML noun did not request reconnect on WebSocket loss. | `applicationReconnect=true`; the WebSocket setup restores the Redis session and replays a pending debrief. | Corrected against current Twilio docs; live reconnect not tested. |
| P1-004 | P1 | SMS retries could produce duplicates after an ambiguous provider response. | A request can reach Twilio while the application loses its response. | Durable unique call/ending reservation; ambiguous status is marked `unknown` and never retried blindly. Signed status callback tracks provider delivery state. | Corrected in code; live callback not tested. |
| P1-005 | P1 | The original deployment build did not include the React static site. | Backend-only Docker build context could not access the frontend. | Root multi-stage Dockerfile builds Vite and copies output into FastAPI static files. | Corrected; image build not run here. |
| P1-006 | P1 | The original privacy notice had no enforceable application retention period. | No deletion service existed. | Configurable 90-day SQL cleanup deletes calls and related SMS rows; Redis session TTL remains separate. | Corrected in code; deletion not yet tested against a live database. |
| P1-007 | P1 | Gemini 2.0 Flash was retired before this implementation date. | The requested model ID was no longer available. | Model ID is configurable and defaults to Google's generally available `gemini-3.8-flash`. | Verified against Google's published lifecycle table. |
| P1-008 | P1 | The root `.env` was not loaded when running Uvicorn from the backend folder. | Pydantic settings used a working-directory-relative `.env` path. | Settings now resolve the repository root from the config module path. | Corrected; local startup test pending. |
