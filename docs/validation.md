# Validation and CI

## Verified automated checks

GitHub Actions run **#22** (run ID `52178871223`) completed successfully
against the merged implementation revision
`7761827feb324e1f611e78fb1775db367f42ca9a`.

All six jobs passed:

- Backend Ruff lint and formatting on Python 3.11.
- Backend Ruff lint and formatting on Python 3.12.
- Backend migrations and tests on Python 3.11: **30 passed**.
- Backend migrations and tests on Python 3.12: **30 passed**.
- Production Vite frontend build on Node.js 22.
- Docker Compose configuration validation and production Docker image build.

The workflow is defined at `.github/workflows/ci.yml` and runs on pushes to
`main` and `perez`, pull requests targeting `main`, and manual dispatch.
It uses disposable PostgreSQL 16 and Redis 7 services for backend migration
and test jobs. The formatter maintenance workflow is
`.github/workflows/python-format.yml`; its latest run completed successfully
with no further changes required.

The automated suite does not require Twilio or Gemini credentials. Passing CI
does not establish PSTN, SMS carrier delivery, AI response quality, or live
concurrent-call capacity.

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

These checks still require a public, credentialed staging deployment and real
operator/provider accounts:

- Inbound Twilio call and Conversation Relay audio interaction.
- WebSocket disconnect/reconnect recovery during an active call.
- SMS handset receipt and signed delivery-status callback.
- Gemini Broker and debrief latency, response quality and timeout fallback.
- A 20-concurrent-call load test, including database, Redis and provider limits.
- Operator-approved privacy contact details and retention policy.

Do not describe these as passed until actual staging results are recorded.
