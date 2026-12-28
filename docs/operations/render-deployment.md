# Render free deployment guide

This repository is configured for a **free testing deployment** on Render. It
is not a production hosting profile and must not be described as always-on or
durable.

## What will be created

The Blueprint creates three services in the Frankfurt region:

| Resource | Render plan | Purpose | Free-tier constraint |
|---|---|---|---|
| `ask-for-the-title` | Free Web Service | FastAPI, React static app, Twilio HTTP and WebSocket endpoints | 512 MB RAM; sleeps after 15 minutes without inbound traffic; cold start is about one minute. |
| `ask-for-the-title-db` | Free PostgreSQL | Call metadata, turns, flags, endings and SMS ledger | 1 GB; expires 30 days after creation; no backups or managed connection pooling. |
| `ask-for-the-title-cache` | Free Key Value | Active Conversation Relay call state and rate-limit storage | In-memory only; Render restarts or maintenance can erase all active keys. |

Render currently includes 750 free web-service instance hours per workspace per
calendar month. Free services also use the workspace's included bandwidth and
build-pipeline allowances. Monitor **Billing → Monthly Included Usage** in the
Render Dashboard. If included limits are exhausted and no payment method is
attached, Render suspends affected free services or disables new builds rather
than charging a card.

Official limits:
- [Render free instance limits](https://render.com/docs/free)
- [Render first deployment walkthrough](https://render.com/docs/your-first-deploy)
- [Render Blueprint specification](https://render.com/docs/blueprint-spec)

**Important:** a free PostgreSQL database is temporary. Export anything you
need before day 30, or upgrade it before the expiry and grace period end. Free
Key Value does not persist data across restarts. Neither resource is suitable
for storing important or irreplaceable records. Render Free is suitable for
previewing this app and exercising the setup; it is not suitable for a
production phone service or a guaranteed judging endpoint.

Twilio phone numbers, call minutes and SMS, and Google Gemini API usage are
billed independently by those providers. Free Render hosting does not make
those services free.

## Before opening Render

1. Merge the free deployment changes into the repository's `main` branch.
2. Ensure you have access to the Render workspace connected to
   `PerezChris99/Ask-for-the-title`.
3. Prepare the provider credentials listed under [required environment variables](#4-add-the-application-secrets).
4. Do not add a payment method or choose a paid plan merely to create these
   three Free resources.

The existing Render Blueprint is configured for this repository, the
`main` branch and the root `render.yaml` file. You do not need to create a
second Blueprint.

## Step-by-step in the Render Dashboard

### 1. Sign in and open the existing Blueprint

1. Open [https://dashboard.render.com](https://dashboard.render.com).
2. Sign in to the same Render workspace already connected to this repository.
3. Open **Blueprints** from the dashboard navigation.
4. Select **Ask for the Title**.
5. Confirm the source repository is
   `https://github.com/PerezChris99/Ask-for-the-title`, the branch is
   `main`, and the Blueprint path is `render.yaml`.

If the GitHub repository is not listed, open Render **Account Settings** and
connect GitHub under **Git Deployment Credentials**, then return to the
Blueprint.

### 2. Preview the Blueprint

1. Open the Blueprint's sync/preview action. The wording can vary slightly in
   the Render dashboard.
2. Render reads `render.yaml` and prepares a plan.
3. Check that the plan contains exactly these three resources:
   - one Web Service named `ask-for-the-title` on **Free**;
   - one PostgreSQL database named `ask-for-the-title-db` on **Free**;
   - one Key Value instance named `ask-for-the-title-cache` on **Free**.
4. Confirm all three are in **Frankfurt**.
5. Stop if any resource shows a paid compute plan, a paid disk, or an estimated
   charge. Do not approve a paid plan as part of this free setup.

A Blueprint preview does not create the resources. Review the plan first.

### 3. Create the three Free resources

After confirming the preview contains only Free resources, use Render's
**Apply/Approve** action for the Blueprint's first sync. Wait for Render to
create the service and datastores.

Do not choose a paid plan during any creation prompt. Do not add a persistent
disk: Free web services cannot use one.

### 4. Add the application secrets

Open the new `ask-for-the-title` Web Service, then open **Environment**.
Set the following values. Never put these secrets in GitHub, the README, or a
message to another person.

| Variable | Value |
|---|---|
| `TWILIO_ACCOUNT_SID` | Account SID from the Twilio Console. |
| `TWILIO_AUTH_TOKEN` | Auth Token from the Twilio Console. Treat it like a password. |
| `TWILIO_PHONE_NUMBER` | Your Twilio voice-capable number in E.164 format, e.g. `+1...` or `+256...` according to the number actually assigned to your account. |
| `GOOGLE_API_KEY` | API key for the Google Gemini project used by the app. |
| `ADMIN_EMAIL` | Email address for the private operator dashboard. |
| `ADMIN_PASSWORD_HASH` | PBKDF2 hash generated locally; do not enter the plaintext password. |
| `CALL_RETENTION_DAYS` | The retention period approved by the operator. The application default is 90 days if this variable is omitted. |

Render supplies or generates the other deployment values:
- `DATABASE_URL` from the PostgreSQL resource;
- `REDIS_URL` from the Key Value resource;
- `JWT_SECRET` generated by the Blueprint;
- `RENDER_EXTERNAL_URL` for the web service.

The frontend and webhook origins are derived from `RENDER_EXTERNAL_URL`.
Do not paste a guessed URL into `PUBLIC_BASE_URL` or
`ALLOWED_FRONTEND_ORIGIN`.

#### Generate the dashboard password hash

From a local copy of the repository, run:

```bash
python backend/scripts/hash_password.py
```

Enter a strong password of at least 14 characters when prompted. Copy the
single hash printed by the script into Render's `ADMIN_PASSWORD_HASH`
environment variable. Store the plaintext password in your own password
manager. Do not commit either value.

After adding all manual values, click **Save, Rebuild, and Deploy** (or the
equivalent environment-save/deploy action in the current dashboard). The first
deployment may fail or remain unhealthy until every required production value
is present; check the Environment page before troubleshooting code.

The migration runs in the container entrypoint because Render's
`preDeployCommand` is only available on paid web services. On Free, the entrypoint
applies migrations before starting Uvicorn. Keep the deployment to one web
instance so two app containers do not race to migrate the same database.

### 5. Watch the first deployment

Open the service's **Events** and **Logs** tabs.

The Docker build should:
1. install the locked frontend dependencies;
2. build the React/Vite site into the FastAPI static directory;
3. install the Python application;
4. run `alembic upgrade head` from the Docker container startup command;
5. start Uvicorn on Render's supplied `PORT` only after migrations succeed.

Wait until the deployment is marked **Live**. If it fails, inspect the first
exception in the deploy logs rather than repeatedly redeploying.

### 6. Verify the hosted application

Replace `<service-name>` below with the actual hostname shown by Render:

- `https://<service-name>.onrender.com/healthz` should return HTTP 200.
- `https://<service-name>.onrender.com/readyz` should return HTTP 200 and
  report both `database: ok` and `redis: ok`.
- `https://<service-name>.onrender.com/debrief` should load the public app.
- `https://<service-name>.onrender.com/login` should load the operator login.

If `/healthz` works but `/readyz` returns 503, inspect the database and
Key Value connections and service logs. Do not expose the values of
`DATABASE_URL` or `REDIS_URL` when asking for help.

### 7. Connect Twilio Voice

In the Twilio Console:

1. Open **Phone Numbers → Manage → Active numbers**.
2. Select the voice-capable Twilio number set in `TWILIO_PHONE_NUMBER`.
3. Under **Voice Configuration**, set **A call comes in** to a webhook:
   `https://<service-name>.onrender.com/twiml`.
4. Set the method to **HTTP POST**, then save.
5. Call the Twilio number from an allowed test phone and inspect the Render
   logs while testing.

The application builds its Conversation Relay WSS endpoint from the Render
HTTPS origin. Use a real call to verify the Twilio-to-Render WebSocket
connection, caller interruption, all ending paths and the SMS delivery
callback. A successful web deployment does not prove these provider flows.

### 8. Warm the service before a planned test

Free Web Services sleep after 15 minutes without inbound traffic. Just before
a planned call, open `/healthz` in a browser and wait for the response, then
check `/readyz`. This can wake the service, but it does not prevent it from
sleeping again after inactivity. The first call after sleep can be unreliable
for a real-time phone webhook because the service needs time to start.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Deployment exits immediately | Confirm `APP_ENV=production`, Twilio and Gemini credentials, `ADMIN_EMAIL`, `ADMIN_PASSWORD_HASH` and a generated `JWT_SECRET` are present. |
| `/readyz` returns 503 | Confirm the Blueprint connected `DATABASE_URL` and `REDIS_URL`; check that PostgreSQL and Key Value show Available in the same region. |
| Migration fails | Read the Alembic traceback and confirm the database resource is Available and its connection reference is set. |
| App is slow on first visit | The Free Web Service may have been asleep; allow its cold start to complete. |
| Active call state disappears | Free Key Value can lose all keys on restart. This is a free-tier limitation, not a caller action. |
| Calls fail after inactivity | Wake the web service before testing; free compute is not an always-on telephony host. |
| New deploys are disabled | Check Billing → Monthly Included Usage for build-pipeline limits. |

## When to move beyond Free

For a dependable public judge endpoint or production phone experience, move
the web service to an always-on paid instance and replace the temporary
PostgreSQL and volatile Key Value resources with durable, appropriately sized
datastores. Before doing that, run real PSTN/SMS acceptance tests and load
tests; the current CI tests and WebSocket simulation are not proof of
concurrent real calls.

Never use this free deployment for confidential or real property documents,
identity documents, payment information, or irreplaceable caller records.
