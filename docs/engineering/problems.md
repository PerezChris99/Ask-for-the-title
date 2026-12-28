# Problems discovered and fixes

This log distinguishes fixes in code from evidence obtained in an automated or
live production environment. A passing unit test does not prove a real PSTN
call, handset delivery or provider behaviour.

| ID | Severity | Finding | Root cause | Fix | Re-audit status |
|---|---|---|---|---|---|
| P1-001 | P1 | Empty repository required an initial commit before a development branch could be created. | The repository had no commit/ref. | Bootstrap commit established main; perez was then created. | Branches compared after merge. |
| P1-002 | P1 | Redis availability values could become stale in modules importing a boolean. | Importing a module-level boolean copies its value. | Read live attributes from the Redis client module. | CI uses Redis service; live failover/reconnect still requires staging. |
| P1-003 | P1 | Conversation Relay needed an explicit reconnect path. | Initial TwiML did not request application reconnection. | Enable applicationReconnect and restore state by CallSid on setup. | Protocol code is tested; real Twilio reconnect remains unverified. |
| P1-004 | P1 | SMS retries could duplicate an ambiguous provider send. | Twilio may accept a message while the response is lost. | Unique call/ending reservation; unknown status is not blindly retried; signed callback tracks delivery. | Code and CI verified; carrier delivery untested. |
| P1-005 | P1 | Frontend static files were missing from the original production container. | Build output was copied from the wrong directory. | Multi-stage image copies Vite's configured backend/app/static output. | Production Docker image built successfully in CI before the latest deployment changes; current revision is being revalidated. |
| P1-006 | P1 | Call and SMS data had no application retention policy. | No cleanup service existed. | Configurable SQL deletion, default 90 days; independent Redis TTL. | Cleanup code exists; verify against production data and operator policy. |
| P1-007 | P1 | Gemini 2.0 Flash was retired. | Original build specification used a retired model ID. | Configurable model defaults to gemini-3.8-flash. | Model remains configurable; live key and response quality not tested. |
| P1-008 | P1 | Root .env was not resolved when Uvicorn was run from backend. | Settings used a working-directory-relative path. | Resolve repository root from the configuration file. | Covered by application setup; live local startup still recommended. |
| P1-009 | P1 | A simple price question could be counted as detecting a suspiciously low price. | The regex treated any mention of price/how much/cost as a market comparison. | Require low-price/market-comparison wording; add negative test for a plain price question. | Regression tests added; 45 tests pass on Python 3.11 and 3.12. |
| P1-010 | P1 | Generic bank references could be counted as a cash-only concern. | The cash pattern matched the word bank alone. | Require bank transfer/payment or verification/receipt language. | Regression tests added; current CI pending. |
| P1-011 | P1 | Conditional payment could be treated as agreement to pay. | The phrase "I can pay" matched even when followed by "after verification". | Detect conditional payment first and exclude it from immediate agreement. | Regression tests added; current CI pending. |
| P1-012 | P1 | An SMS provider failure could prevent the caller hearing the debrief. | A production SMS error propagated out of the ending routine. | Catch SMS errors, log them and continue voice debrief/end; the ledger retains ambiguous status. | Regression test added; current CI pending. |
| P1-013 | P1 | Render's default external URL was not being used by the app unless duplicated as self-referencing environment keys. | The service origin was coupled to explicit Blueprint env entries. | Read RENDER_EXTERNAL_URL directly and derive public/CORS origins when no explicit override is set. | Config regression tests added; 45 tests pass on Python 3.11 and 3.12. |
| P1-014 | P1 | The example JWT secret met the length check and could pass production validation. | Validation rejected development-only strings but not the published example placeholder. | Reject known placeholder prefixes as well as short/development secrets. | Config regression test added; passing CI on Python 3.11 and 3.12. |

| P1-015 | P1 | A disconnect during locked debrief playback could mark the session ended and delete Redis state before Relay reconnected. | The disconnect handler cancelled pending playback but always set ENDED. | Preserve DEBRIEF while playback is pending so reconnect setup can replay the stored debrief; leave already-completed ENDED calls unchanged. | Regression tests added for pending and completed playback; current PR CI pending. |
