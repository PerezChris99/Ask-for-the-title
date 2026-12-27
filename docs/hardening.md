# Security and reliability baseline

- Secrets are environment-only; never commit a real `.env`.
- Twilio HTTP and WebSocket requests validate `X-Twilio-Signature`.
- Dashboard and call-detail APIs require JWT authentication.
- CORS is restricted to the configured frontend origin.
- Security headers are applied to HTTP responses.
- Caller phone numbers are masked in structured logs.
- Session state is stored in Redis; local memory is only a development fallback.
- Webhooks and SMS use call-SID and ending idempotency keys.
- SQLAlchemy uses async database access and bounded connection pooling.
- Inputs are validated; no shell execution or dynamic SQL is used.
- Public debrief output must not expose call records or caller phone numbers.
