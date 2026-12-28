# Deployment

## Local container deployment

The root Dockerfile builds the Vite frontend in a Node.js stage and copies the
generated static site into the FastAPI image. The image runs as a non-root user
and binds to the port supplied by the hosting platform (8000 by default).

For local use:

```bash
cp .env.example .env
# Change POSTGRES_PASSWORD and DATABASE_URL to use the same local password.
docker compose up --build
```

Docker Compose starts PostgreSQL and Redis, waits for their health checks,
runs the Alembic migration once, then starts Uvicorn. The app is available at
http://localhost:8000/debrief; health endpoints are /healthz and /readyz.

## Production requirements

- Use HTTPS and WSS. Conversation Relay's WebSocket URL is derived from
  PUBLIC_BASE_URL.
- Set a unique, non-placeholder JWT_SECRET of at least 32 characters.
- Configure managed PostgreSQL and a persistent Redis-compatible service.
  Do not use the local development database password.
- Configure TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and an E.164
  TWILIO_PHONE_NUMBER; accept the required Conversation Relay AI/ML feature
  terms in the Twilio account.
- Configure GOOGLE_API_KEY and confirm GEMINI_MODEL is available to the
  selected Google project.
- Configure ADMIN_EMAIL and ADMIN_PASSWORD_HASH. Never deploy a plaintext
  administrator password.
- Set CALL_RETENTION_DAYS only after the operator has approved the retention
  period.
- Publish the operator's legal identity and privacy/security contact before
  broad public use.
- Verify /readyz returns HTTP 200 before configuring the Twilio number.

The Docker image runs `alembic upgrade head` in its container entrypoint
before starting Uvicorn. This is compatible with Render Free, where Render's
`preDeployCommand` feature is unavailable. For another hosting platform, run
Alembic as a single release migration job before starting application
instances; do not let multiple replicas race to apply schema changes.

## Administrator password

From the repository root:

```bash
python backend/scripts/hash_password.py
```

Copy the generated PBKDF2 hash to ADMIN_PASSWORD_HASH and set ADMIN_EMAIL in
the protected hosting environment. The script prompts for the password and
does not write plaintext credentials to disk.

## Twilio number configuration

Configure the number's incoming voice webhook to:

```
POST https://YOUR_DOMAIN/twiml
```

The service creates the Conversation Relay WebSocket URL at /ws using the
configured public HTTPS origin. Twilio's SMS status callback is
`POST https://YOUR_DOMAIN/twilio/sms/status`.

Before release, test an inbound call, completed-turn processing, interruption,
WebSocket reconnection, each ending, a real handset SMS and the signed delivery
status callback using a real Twilio number.
