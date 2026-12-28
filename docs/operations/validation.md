# Validation and CI

## Latest verified automated baseline

The last fully confirmed green baseline was GitHub Actions run #41
(run ID `52179865621`): six jobs passed and the suite reported 33 tests
passing on both Python 3.11 and Python 3.12. That run predates the current
README rewrite, documentation relocation, frontend lockfile conversion,
classifier corrections and Render deployment changes. It is retained here
as historical evidence only; it is not a verification claim for the current
branch head.

The release gate for the current revision is the latest CI run attached to
the pull request. Do not merge until that run completes successfully.

## What CI checks

The committed workflow at `.github/workflows/ci.yml` runs on pushes to
`main` and `perez`, pull requests targeting `main`, and manual dispatch.

Its six jobs cover:

- Ruff lint on Python 3.11 and 3.12 for application code, tests and backend
  utility scripts.
- Ruff formatting verification on Python 3.11 and 3.12 for the same paths.
- Alembic migration against disposable PostgreSQL 16 and the backend test
  suite against PostgreSQL 16 and Redis 7, on Python 3.11 and 3.12.
- Locked frontend installation with `npm ci` and a production Vite build on
  Node.js 22.
- Docker Compose configuration validation.
- Production multi-stage Docker image build using the same frontend lockfile.

The frontend dependency lockfile is `frontend/package-lock.json`; both Docker
and CI use `npm ci` so their package resolution is repeatable.

CI does not establish PSTN behaviour, SMS carrier delivery, Gemini response
quality or live concurrent-call capacity.

## Run checks locally

Run backend checks from the repository root:

```bash
cd backend
python -m pip install -e ".[dev]"
ruff check app tests scripts
ruff format --check app tests scripts
alembic upgrade head
pytest -q
```

Build and validate the frontend and container from the root:

```bash
cd frontend
npm ci
npm run build
cd ..
cp .env.example .env
docker compose config --quiet
docker build --tag ask-for-the-title:local .
```

For backend tests, PostgreSQL and Redis must be reachable. Use test-only
credentials; do not point tests at production data.

## Render deployment state

The root `render.yaml` Blueprint is committed and an object exists in the
connected Render workspace. The initial plan was blocked by
`need_payment_info` for the paid web, PostgreSQL and Key Value resources.
No application resources have been provisioned and no service is deployed.

The application configuration is intentionally fail-closed. Deployment still
requires Twilio Account SID, auth token and E.164 phone number; a Google API
key; an administrator email and password hash; an operator-approved
`CALL_RETENTION_DAYS`; and workspace payment details. Render supplies
`RENDER_EXTERNAL_URL`, the JWT secret (generated), and linked database/cache
connection strings.

## Live staging acceptance still outstanding

The following require a public, credentialed deployment and real provider
accounts:

- Inbound Twilio call and Conversation Relay audio interaction.
- Caller interruption and WebSocket disconnect/reconnect recovery.
- All four endings exercised by real call behaviour.
- SMS handset receipt and signed delivery-status callback.
- Gemini Broker and debrief latency, response quality and timeout fallback.
- A real 20-concurrent-PSTN-call load test. The repository's WebSocket
  simulation is not a substitute.
- Operator-approved legal identity, privacy contact and retention policy.
- A real phone number or outbound-call trigger and public demo video for judges.

Do not mark these complete until actual staging evidence is recorded.
