# Validation and CI

## Current verified CI result

GitHub Actions run **#145** (run ID `52230903969`) passed on PR #4 head
`0894cd008eaf38dee856285cd55d178a55b69cd6`, which was merged into main by
PR #4.

All six jobs passed:

- Ruff lint and formatting on Python 3.11.
- Ruff lint and formatting on Python 3.12.
- PostgreSQL 16 migration and backend tests on Python 3.11: **47 passed**.
- PostgreSQL 16 migration and backend tests on Python 3.12: **45 passed**.
- Frontend locked dependency install and production Vite build on Node.js 22.
- Docker Compose validation and multi-stage production Docker image build.

The backend test jobs use disposable PostgreSQL 16 and Redis 7 services. The
frontend and Docker image both use the committed `frontend/package-lock.json`
via `npm ci`. The main workflow is `.github/workflows/ci.yml`.

The current CI result verifies automated application checks and container
packaging. It does not establish PSTN call behaviour, SMS carrier delivery,
Gemini response quality or live concurrent-call capacity.

## Run checks locally

From the repository root:

```bash
cd backend
python -m pip install -e ".[dev]"
ruff check app tests scripts
ruff format --check app tests scripts
alembic upgrade head
pytest -q
cd ../frontend
npm ci
npm run build
cd ..
cp .env.example .env
docker compose config --quiet
docker build --tag ask-for-the-title:local .
```

For backend tests, PostgreSQL and Redis must be reachable. Use test-only
credentials; never point the test suite at production data.

## Render deployment state

The root `render.yaml` Blueprint is committed and its YAML schema now passes
Render validation. A Blueprint object exists in the connected Render
workspace. Its resource plan is blocked with `need_payment_info` for the paid
web, PostgreSQL and Key Value resources. No application resources have been
provisioned and no service is deployed.

Production deployment still requires Twilio Account SID, auth token and E.164
phone number; a Google API key; administrator email and password hash; an
operator-approved `CALL_RETENTION_DAYS`; a privacy/legal contact; and payment
details in the Render workspace. Render supplies `RENDER_EXTERNAL_URL`, a
generated JWT secret and the linked database/cache connection strings.

## Live staging acceptance still outstanding

These require a public, credentialed deployment and real provider accounts:

- Inbound Twilio call and Conversation Relay audio interaction.
- Caller interruption and WebSocket disconnect/reconnect recovery.
- All four endings exercised through real call behaviour.
- SMS handset receipt and signed delivery-status callback.
- Gemini Broker and debrief latency, response quality and timeout fallback.
- A real 20-concurrent-PSTN-call load test. The repository WebSocket simulation
  is not a substitute.
- Operator-approved legal identity, privacy contact and retention policy.
- A judge-accessible phone number or outbound-call trigger and a public
  YouTube demo under three minutes.

Do not mark these complete until actual staging evidence is recorded.
