# Security and reliability baseline

- Secrets are environment-only; never commit a real `.env`.
- Twilio HTTP, SMS status and WebSocket callbacks validate
  `X-Twilio-Signature`.
- Dashboard APIs require administrator authentication using a JWT stored in
  an HttpOnly, SameSite=Strict cookie (Secure in production).
- Login and Twilio webhook routes are rate-limited.
- CORS is restricted to the configured frontend origin.
- Security headers and a restrictive content-security policy are applied.
- Caller phone numbers are masked in dashboard responses.
- Session state is stored in Redis; local memory is only a development fallback.
- Production startup fails closed if Redis or PostgreSQL is unavailable.
- Webhooks and SMS use call-SID and ending idempotency keys.
- SQLAlchemy uses async database access, foreign-key cascades and bounded pools.
- Inputs are validated; no shell execution or dynamic SQL is used.
- Public debrief output does not expose call records or caller phone numbers.
- Application call data and linked SMS rows are deleted after the configured
  retention period.
