# Deployment

The backend listens on port 8000 and requires PostgreSQL and Redis. A reverse
proxy or platform ingress must provide HTTPS and WebSocket forwarding.

For local development:

```bash
cp .env.example .env
docker compose up --build
```

Before production:
- Set `APP_ENV=production`.
- Set a unique 32+ character `JWT_SECRET`.
- Set the HTTPS `PUBLIC_BASE_URL` and exact frontend origin.
- Configure PostgreSQL, Redis, Twilio and Google credentials.
- Run Alembic migrations.
- Confirm `/healthz` and `/readyz`.
- Configure the Twilio number after HTTPS/WSS endpoints are reachable.
