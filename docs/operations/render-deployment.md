# Render deployment

The root render.yaml Blueprint defines a Docker web service, PostgreSQL and a
persistent Render Key Value store. All resources are configured for Frankfurt.
The web service uses /readyz for its health check and deploys only after the
linked GitHub checks pass.

The application reads Render's automatically supplied RENDER_EXTERNAL_URL.
When explicit PUBLIC_BASE_URL or ALLOWED_FRONTEND_ORIGIN values are not set,
that origin is used for the public callback URL and same-origin browser access.
Managed PostgreSQL's postgresql:// connection string is normalised to the
asyncpg SQLAlchemy driver. Render's PORT is used by Uvicorn. The pre-deploy
command runs Alembic migrations before the new app version is released.

## Resource profile

The Blueprint requests paid resources:

- Web service: 1 CPU / 2 GB.
- PostgreSQL: 0.5 CPU / 1 GB, 15 GB disk, PostgreSQL 16.
- Key Value: 256 MB with journal-and-snapshot persistence and no eviction.

This is an initial single-instance deployment profile, not a measured
20-concurrent-PSTN-call capacity guarantee. Review the current Render plan and
charges before approving provisioning. The service should be scaled only after
a staging load test measures application, Redis, PostgreSQL and provider
limits.

## Required values

Render generates JWT_SECRET and provides the PostgreSQL and Key Value
connection strings. RENDER_EXTERNAL_URL is supplied by the web service.
These values must be provided manually through the Render Blueprint setup or
the service Environment page:

- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN
- TWILIO_PHONE_NUMBER (E.164 format)
- GOOGLE_API_KEY
- ADMIN_EMAIL
- ADMIN_PASSWORD_HASH
- CALL_RETENTION_DAYS (operator-approved value)

Generate the administrator password hash with
`python backend/scripts/hash_password.py`. Do not put a plaintext password,
Twilio token, Gemini key or other secret in Git or render.yaml.

Because this Blueprint object has already been created, Render will not
re-prompt for `sync: false` values on subsequent Blueprint updates. After the
resources are provisioned, enter the missing Twilio, Google, administrator and
retention values manually on the web service Environment page.

A custom domain can be attached after its owner and DNS are confirmed. When
using one, set PUBLIC_BASE_URL and ALLOWED_FRONTEND_ORIGIN to the exact HTTPS
origin for that domain; otherwise the app derives the default onrender origin
from RENDER_EXTERNAL_URL.

## Current account state

The Blueprint object exists in the connected Render workspace, but the first
plan was rejected with `need_payment_info` for the paid web, PostgreSQL and
Key Value resources. No application resources have been provisioned and no
service is deployed. Add payment information before requesting another plan.
This is an account-level blocker, not an application build failure.

## Apply sequence

1. Add payment information to the connected Render workspace.
2. Re-plan the Blueprint from the public GitHub repository and inspect the
   exact resources, region, plan sizes and charges.
3. Supply all required manual environment values securely in Render.
4. Approve the first Blueprint sync only after reviewing the plan and ensuring
   the production secrets and operator-approved values are present.
5. Wait for the Docker build, migration pre-deploy step and service deployment.
6. Verify /readyz returns HTTP 200.
7. Configure the Twilio voice webhook as
   `POST https://<render-host>/twiml` and test the live WSS handshake.
8. Test real SMS delivery and callback, Gemini responses and all four ending
   paths, then run the 20-session protocol simulation and a separate real
   PSTN load test appropriate to the available provider capacity.

A successful Render build or /readyz response is not evidence that a live
Twilio call, SMS, Gemini response or 20 concurrent PSTN calls have passed.
