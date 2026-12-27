# Deployment

## Container build

The root Dockerfile builds the Vite application in a Node stage, installs the
Python API in a Python stage, copies the generated frontend into
`backend/app/static`, applies the Alembic migration and starts Uvicorn as a
non-root user.

For local use:

```bash
cp .env.example .env
# Change POSTGRES_PASSWORD and DATABASE_URL to use the same strong password.
docker compose up --build
```

The app is available at `http://localhost:8000/debrief`; API health endpoints
are `/healthz` and `/readyz`.

## Production requirements

- Use an HTTPS `PUBLIC_BASE_URL` and a public WSS route at `/ws`.
- Set a unique 32+ character `JWT_SECRET`.
- Configure PostgreSQL and Redis with managed credentials and persistent
  storage. Do not use the development database password.
- Configure Twilio account SID, auth token, voice/messaging number and
  Conversation Relay permissions.
- Configure Google API key and confirm `GEMINI_MODEL` is available in the
  selected Google project and region.
- Configure `ADMIN_EMAIL` and `ADMIN_PASSWORD_HASH` using the password hash
  helper; do not deploy a plaintext password.
- Set the exact browser origin in `ALLOWED_FRONTEND_ORIGIN`.
- Set the desired `CALL_RETENTION_DAYS` and the operator's privacy contact.
- Run `/readyz` and verify its HTTP status is 200 before pointing Twilio at the
  deployment.

The container runs `alembic upgrade head` before Uvicorn. For a multi-replica
deployment, use a single migration job in the platform's release phase rather
than allowing several instances to run migrations concurrently.

## Twilio number configuration

Configure the number's incoming voice webhook to
`POST https://YOUR_DOMAIN/twiml`. Confirm the account has accepted the
Predictive and Generative AI/ML Features Addendum required for Conversation
Relay. Test an inbound call, caller interruption, WebSocket reconnect and SMS
delivery using a real Twilio number before release.
