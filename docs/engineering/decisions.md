# Architecture and implementation decisions

## D-001 — Empty repository bootstrap
GitHub cannot create a branch when the repository has no commit. A minimal
bootstrap README was committed to main only to establish the first commit;
perez was created immediately and is the implementation branch. Final
production changes are merged through pull requests.

## D-002 — Gemini model identifier
The initial specification named Gemini 2.0 Flash, which Google retired on
June 1, 2026. The implementation uses the configurable GEMINI_MODEL setting
and defaults to gemini-3.8-flash. Set another supported model ID in the
environment without changing application code.

## D-003 — Conversation Relay protocol
The WebSocket handler authenticates Twilio's initial handshake using
X-Twilio-Signature, handles setup, processes completed prompt turns only when
last=true, preserves state on interruption and reconnect, and uses text and
end outbound messages. applicationReconnect=true is enabled.

## D-004 — Data retention
Call, transcript, red-flag, ending and SMS ledger rows are deleted after the
configurable retention period (default 90 days). Redis active-call state has a
separate TTL. The operator must approve the retention period and provide the
privacy contact before broad public use.

## D-005 — Continuous integration
The original build specification prohibited CI workflows. The project has
since adopted GitHub Actions because the code is now merged to main and the
hackathon deliverable benefits from repeatable, judge-verifiable checks.
The current workflow validates Python lint/format/tests on Python 3.11 and
3.12, PostgreSQL migrations, frontend build, Docker Compose and the production
Docker image. The old one-time Python formatting helper is not part of the
release workflow.

## D-006 — Deterministic educational scoring
The eight warning-sign categories are raised by caller wording in completed
transcript turns. They are not model judgements and do not establish that a
real transaction is fraudulent. The Broker prompt does not receive the
hidden score. Ending logic remains deterministic; the separate debrief runs
only after the ending is locked.

## D-007 — Render service origin and migrations
Render injects RENDER_EXTERNAL_URL. Settings uses it as the public base URL
and allowed frontend origin when explicit origin overrides are absent. The
Blueprint runs Alembic as a pre-deploy command. The Docker image starts
Uvicorn on the platform PORT; Docker Compose keeps a local migration command.


## D-008 — Google Agent Development Kit for model execution

Broker and debrief text generation now run through separate Google ADK
`LlmAgent` instances and `InMemoryRunner` execution boundaries. Both use the
configured Gemini model and the existing `GOOGLE_API_KEY`; the ADK Gemini
model receives the key explicitly through `client_kwargs` rather than relying
on process-global environment mutation.

Each model invocation creates a temporary ADK session and deletes it in a
`finally` block. The application continues to own real call history in Redis
and durable records in PostgreSQL. ADK is not a second source of truth.

The classifier and ending service remain deterministic Python code.
Conversation Relay continues to own voice input/output and interruption.
No multi-agent delegation, tools, retrieval or autonomous model actions are
introduced because the current two-generation-task design does not require
them. The ADK dependency is pinned to the 2.17.1 API line used by this
integration; upgrade only with CI and staging validation.
