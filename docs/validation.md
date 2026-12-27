# Validation and CI

## Automated checks

The GitHub Actions workflow at `.github/workflows/ci.yml` runs on pushes to
`main` and `perez`, pull requests targeting `main`, and manual dispatch.

It checks:

1. Ruff lint and formatting for the backend on Python 3.11 and 3.12.
2. Alembic migrations and the backend test suite on Python 3.11 and 3.12,
   using disposable PostgreSQL 16 and Redis 7 services.
3. A production Vite build on Node.js 22.
4. Docker Compose configuration and the production Docker image build.

The workflow does not require Twilio or Gemini credentials. Provider integration
and PSTN behaviour are tested separately in a real staging environment.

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

The following are not established by CI and must be recorded from a live,
credentialed staging deployment:

- Inbound Twilio call and Conversation Relay audio interaction.
- WebSocket disconnect/reconnect recovery during an active call.
- SMS handset receipt and signed delivery-status callback.
- Gemini Broker and debrief latency, response quality and timeout fallback.
- A 20-concurrent-call load test, including database, Redis and provider limits.
- Operator-approved privacy contact details and retention policy.

Do not describe these as passed until there are real test results.
