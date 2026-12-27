# Ask for the Title

**A plot of land. A plot twist.**

A voice-first fraud-awareness experience built for the Twilio Voice AI Hackathon. A caller speaks to a fictional, fast-talking land broker in Namugongo. The caller's questions are scored by deterministic rules, the Broker stays in character until an ending is reached, and a separate debrief explains the warning signs. A short checklist is submitted by SMS.

> This is an educational role-play. It does not authenticate land titles, investigate real sellers or replace Ugandan legal, land-registry or surveying professionals.

## What the caller experiences

1. A phone call opens with a fictional fifty-by-one-hundred plot in Namugongo, priced at five million Ugandan shillings.
2. The caller can interrupt and ask the Broker questions.
3. A deterministic classifier checks eight caller-question categories. The Broker does not receive the score.
4. One of four endings is locked: `CAUGHT_IT`, `HALF_CAUGHT`, `SCAMMED` or `WALKED_AWAY`.
5. A separate debrief agent explains what was checked and what still needs independent verification.
6. The service submits a checklist SMS to the caller, then ends the Conversation Relay session.
7. The public debrief page explains the four outcomes and the complete checklist. The private dashboard shows aggregate patterns and authorised call records.

## Architecture

```mermaid
flowchart LR
    Caller[Caller / PSTN] --> Voice[Twilio Voice + Conversation Relay]
    Voice <-->|Signed WebSocket| API[FastAPI orchestration]
    API --> Classifier[Deterministic red-flag rules]
    API <-->|Active session| Redis[(Redis)]
    API -->|Calls and audit records| Postgres[(PostgreSQL)]
    API -->|Broker and debrief only| Gemini[Google Gemini]
    API -->|Checklist SMS| Messaging[Twilio Messaging]
    Browser[React / Vite] -->|Public learning pages| API
    Browser -->|Cookie-authenticated API| API
    API --> Postgres
```

The Broker prompt is separate from the debrief prompt. The Broker receives only recent caller/Broker dialogue; the debrief agent runs after deterministic ending logic has locked an outcome. Redis holds resumable live-call state. PostgreSQL holds durable call records. The React app builds into FastAPI's static directory.

## Technology

| Layer | Technology |
|---|---|
| Phone and speech | Twilio Programmable Voice, Conversation Relay and Twilio Messaging |
| Backend | Python 3.11+, FastAPI, Pydantic, SQLAlchemy 2 and Alembic |
| AI | Google Gemini API through the Google Gen AI Python SDK |
| Data | PostgreSQL and Redis |
| Frontend | React 18, Vite 8, Tailwind CSS, Recharts and Lucide |
| Packaging | Multi-stage Docker build and Docker Compose |

## Eight red-flag checks

| Code | What the caller checks |
|---|---|
| `NO_TITLE_IN_HAND` | The title document is available to inspect |
| `NO_SURVEY` | Survey plan, measurements and boundaries |
| `NO_SELLER_ID` | Seller identity and ID |
| `PRICE_TOO_LOW` | Price and independent market comparison |
| `URGENCY_PRESSURE` | Pressure to decide immediately |
| `NO_SITE_VISIT` | Visit to the actual land |
| `CASH_ONLY` | Safe payment process and receipt |
| `SELLER_NOT_PRESENT` | Meeting the actual owner |

Each flag is awarded at most once per call, using the caller's completed transcript. The classifier is deterministic and covered by parameterised tests. See [docs/red-flags.md](docs/red-flags.md) and [docs/endings.md](docs/endings.md).

## Run locally

Requirements: Docker Desktop with Compose, or Python 3.11+ and Node.js 22+.

```powershell
Copy-Item .env.example .env
```

Edit `.env` before first startup. Keep `POSTGRES_PASSWORD` and the password
inside `DATABASE_URL` identical. Leave Twilio and Gemini values blank to use
the local Broker fallback for a browser/API demonstration.

```powershell
docker compose up --build
```

Open [http://localhost:8000/debrief](http://localhost:8000/debrief). The API
health endpoints are `/healthz` and `/readyz`. The local dashboard is available
at `/login` after an administrator is configured.

For frontend-only development:

```powershell
cd frontend
npm install
npm run dev
```

For backend development, from the repository root:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Run the frontend dev server separately on port 5173. Its Vite proxy forwards
API, health and Twilio webhook requests to the backend on port 8000.

## Administrator setup

Create a password hash without writing a plaintext password to disk:

```powershell
cd backend
python scripts_hash_password.py
```

Copy the generated hash into `ADMIN_PASSWORD_HASH` in the root `.env`, set
`ADMIN_EMAIL`, and restart the backend. There is no public registration path.

Dashboard sessions use an HttpOnly, SameSite=Strict cookie (Secure in
production). Dashboard APIs require that cookie or a valid bearer token.
Phone numbers are masked in dashboard responses.

## Twilio setup

See [docs/twilio-setup.md](docs/twilio-setup.md). At a minimum:

- Activate the Conversation Relay AI/ML features addendum in the Twilio account.
- Purchase/configure a voice-capable phone number.
- Deploy this API behind public HTTPS and WSS.
- Set the number's Voice webhook to `POST https://YOUR_DOMAIN/twiml`.
- Configure Twilio account SID, auth token and E.164 phone number in the secret
  environment.
- Verify the inbound call, caller interruptions, automatic WebSocket reconnect,
  signed SMS callback and actual handset delivery.

A protocol-level WebSocket simulation is not proof of a real PSTN call.

## Tests and local checks

```powershell
cd backend
pip install -e ".[dev]"
python -m pytest -q
python -m ruff check app tests
```

A scripted WebSocket concurrency exercise is available for a non-production
deployment:

```powershell
python scripts/load-test.py --base-url http://localhost:8000 --concurrency 20
```

It exercises the Relay message contract. It does **not** create twenty real
PSTN calls, measure Twilio's carrier path, or verify the production Gemini/SMS
latency budget.

To load synthetic dashboard records in a local database:

```powershell
python scripts/seed_calls.py
```

The script refuses to run with `APP_ENV=production`. Synthetic records must
not be confused with real caller activity.

## Data retention and privacy

Default application retention is 90 days, configurable with
`CALL_RETENTION_DAYS`. A cleanup task runs at startup in production and at the
configured interval. Redis session state has a separate one-hour default TTL.
This cleanup does not control retention by Twilio, Google or hosting providers.

The public pages do not expose transcripts or personal call data. The private
dashboard is authenticated. See [Privacy](frontend/src/pages/Privacy.jsx) and
[docs/retention.md](docs/retention.md). The operator's legal identity and
privacy/security contact still need to be added before a broad public launch.

## Current release boundary

The repository contains the application code, schema migration, local
container build, public frontend, protected dashboard, deterministic scoring,
Twilio handlers, retention worker, tests and runbooks.

The following cannot be marked complete until real external accounts and a
public environment are used:

- Real Twilio PSTN calls, WSS reconnects and SMS handset delivery.
- Gemini model access, quality review and measured response latency using the
  production Google project and region.
- Load benchmarks through real Twilio calls and the provisioned database/cache.
- The operator's legal identity, privacy contact and final retention approval.
- Production secrets, managed database/cache, phone number and hosting configuration.

No live calls, successful SMS deliveries, production benchmarks or external
deployment are claimed by this repository.
