# Validation and CI

## Verified automated checks

GitHub Actions run **#37** (run ID `52179651755`) completed successfully
against revision `047f635c173420b8c68b594ab432b44eeed2174d`.

All six jobs passed:

- Backend Ruff lint and formatting on Python 3.11.
- Backend Ruff lint and formatting on Python 3.12.
- PostgreSQL migrations and backend tests on Python 3.11: **33 passed**.
- PostgreSQL migrations and backend tests on Python 3.12: **33 passed**.
- Production Vite frontend build on Node.js 22.
- Docker Compose configuration validation and production Docker image build.

The suite includes regression tests for managed PostgreSQL URLs: Render's
`postgresql://` connection string is normalized to the async SQLAlchemy
`postgresql+asyncpg://` driver. The container also binds to the hosting
platform's `PORT`, with `8000` as its local default.

The GitHub Actions workflow at `.github/workflows/ci.yml` runs on pushes to
`main` and `perez`, pull requests targeting `main`, and manual dispatch.
It uses disposable PostgreSQL 16 and Redis 7 services for backend migration
and test jobs. The formatter workflow is
`.github/workflows/python-format.yml`; its latest run completed successfully
with no further changes required.

CI does not establish PSTN behaviour, SMS carrier delivery, AI response
quality, or live concurrent-call capacity.

## Render deployment preparation

The root `render.yaml` Blueprint and `docs/render-deployment.md` are
committed. The Render Blueprint object was created, but its initial plan was
blocked with `need_payment_info` for the paid web, Postgres and Key Value
resources. The connected workspace currently has no deployed resources for
this app; the plan has not been approved and nothing has been provisioned.

The app's production configuration is intentionally fail-closed. The first
deployment still requires Twilio credentials and phone number, a Google API
key, an administrator email and password hash, an operator-approved retention
period, and a Render payment method. The Blueprint generates the JWT secret
and wires the private Postgres and Key Value connection strings.

## Run checks locally

From the repository root:

```bash
cd backend
python -m pip install -e ".[dev]"
ruff check app tests *.py
ruff format --check app tests *.py
alembic upgrade head
pytest -q
cd ../frontend
npm install
npm run build
cd ..
cp .env.example .env
docker compose config --quiet
docker build --tag ask-for-the-title:local .
```

For database-backed backend tests, start PostgreSQL and Redis first and set
`DATABASE_URL` and `REDIS_URL` to reachable service URLs.

## Live staging validation

These checks still require a public, credentialed deployment and real
operator/provider accounts:

- Inbound Twilio call and Conversation Relay audio interaction.
- WebSocket disconnect/reconnect recovery during an active call.
- SMS handset receipt and signed delivery-status callback.
- Gemini Broker and debrief latency, response quality and timeout fallback.
- A 20-concurrent-call load test, including database, Redis and provider limits.
- Operator-approved privacy contact details and retention policy.

Do not describe these as passed until actual staging results are recorded.
