# Ask for the Title

**A voice-first role-play that teaches land buyers which questions to ask before they commit.**

[![CI](https://github.com/PerezChris99/Ask-for-the-title/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/PerezChris99/Ask-for-the-title/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Hackathon:** Twilio Voice AI Hackathon  
**Track:** Track 2 — The Voice-First NPC  
**Repository:** public · MIT  
**Current release state:** application and automated CI are in place; live phone access and Render provisioning remain outstanding.

## Project at a glance

Ask for the Title is an interactive phone-call simulation about land-sale warning signs in Uganda. A caller is introduced to a fictional, fast-talking land broker offering a plot in Namugongo. The caller's task is to ask questions, interrupt, challenge the answers and decide whether to walk away.

This is designed as a character-led voice experience, not a spoken FAQ or ordinary customer-support bot. The caller has to practise the conversation: ask to see the title, question the survey, identify the seller, challenge urgency and understand why payment should wait until checks are complete.

The system observes the caller's completed speech transcript and records which of eight warning-sign categories the caller asked about. The Broker never sees that hidden score. Once an outcome is determined, a separate debrief agent leaves character and explains the checks the caller did and did not make. A checklist SMS is then attempted.

> **Educational boundary:** The broker, plot and sale are fictional. The classifier recognises question patterns; it does not verify a real title, parcel, seller, survey, price or fraud allegation. This is not legal, financial, valuation or surveying advice.

## The case study: practise the conversation, not just the checklist

### The problem

A land buyer can be pressured during a conversation as much as during paperwork. A seller or intermediary may create urgency, defer document checks, avoid identifying the owner, discourage a site visit or push for money before the buyer has independently verified the transaction. A static list of precautions tells people what to check, but does not let them practise asking for those checks when someone is talking them out of it.

### The audience

The primary audience is a first-time or less-experienced land buyer in Uganda, especially someone viewing land around Kampala and nearby areas. The experience uses a fictional Namugongo plot and Ugandan shillings to make the scenario recognisable without representing a real parcel or seller.

### The intervention

The caller has to interrupt a persuasive character and choose what to ask. That is the learning activity. The Broker responds in character, while a separate deterministic service records the caller's questions. Only after the ending is locked does the debrief reveal the educational score and explain what remains to be checked.

The intended outcome is practical: the caller leaves with a repeatable sequence of due-diligence questions, not a claim that software can certify land or detect fraud.

### Why voice and an NPC?

A conventional chatbot lets a user type a careful list of questions at their own pace. This scenario is about speaking up while someone is applying pressure. Twilio Conversation Relay supplies live speech recognition, speech synthesis, turn-taking and interruption events. The Broker gives the experience a consistent fictional persona; the caller's words and interruptions determine the path through the role-play.

## What happens during a call

1. **The pitch.** The caller reaches The Broker, who offers a fictional fifty-by-one-hundred plot in Namugongo for five million Ugandan shillings and adds time pressure.
2. **The questions.** The caller asks about documents, seller identity, price, site access and payment. Conversation Relay handles speech and barge-in.
3. **The scoring.** FastAPI processes completed caller turns. A deterministic Python classifier marks each relevant warning-sign category at most once. The LLM does not choose the score or ending.
4. **The response.** A Google ADK Broker `LlmAgent` generates a short in-character reply using recent caller/Broker dialogue. The prompt is separate from the hidden score. A bounded timeout and deterministic fallback keep the call from depending on Gemini being available.
5. **The outcome.** The ending service locks one of four outcomes using the caller's checks, turn count, explicit payment commitment or walk-away/disconnect state.
6. **The debrief.** A separate Google ADK debrief `LlmAgent` runs only after an ending is locked. It receives the structured caught/missed-check summary. A deterministic fallback explains the result if the model is unavailable.
7. **The checklist.** The application reserves a unique call/ending SMS ledger entry and attempts delivery through Twilio Messaging. Signed delivery callbacks update provider status. Ambiguous sends are recorded as unknown rather than blindly retried.
8. **The learning page.** The React pages explain the four outcomes and the eight checks. An authenticated dashboard gives the operator paginated call records and aggregate views.

## The eight warning-sign checks

A flag means the caller raised the corresponding question in the completed transcript. It is not a finding that a real transaction is fraudulent.

| Code | What the caller practises checking |
|---|---|
| `NO_TITLE_IN_HAND` | Ask to inspect the title document rather than accept a promise that it will arrive later. |
| `NO_SURVEY` | Ask for the survey plan, measurements and boundaries. |
| `NO_SELLER_ID` | Ask who the seller is and verify identity and authority to sell. |
| `PRICE_TOO_LOW` | Challenge a price that appears unusually low or compare it with independent market information. |
| `URGENCY_PRESSURE` | Question pressure to decide or pay immediately. |
| `NO_SITE_VISIT` | Ask to visit the actual parcel. |
| `CASH_ONLY` | Ask for a documented, verifiable payment process and receipt. |
| `SELLER_NOT_PRESENT` | Ask to meet or speak directly with the actual owner. |

Each category can be caught once per call. The classification rules are deterministic and independently testable. See [the red-flag model](docs/product/red-flags.md).

## The four outcomes

| Outcome | Current code condition | Learning message |
|---|---|---|
| `CAUGHT_IT` | Four or more distinct checks caught. | The caller challenged several important points. |
| `HALF_CAUGHT` | Two or three checks caught after at least six completed caller turns. | The caller noticed some issues; other checks remain. |
| `SCAMMED` | Zero or one check caught and the caller explicitly agrees to pay. | The simulation shows the risk of agreeing before checking enough. |
| `WALKED_AWAY` | The caller explicitly walks away, or the call disconnects before another outcome condition applies. | Ending the conversation is a valid safety choice. |

The ending is locked once. These are game outcomes in a fictional training scenario, not classifications of a real person or transaction. The exact decision logic is in [docs/product/endings.md](docs/product/endings.md).

## Architecture and technical implementation

```mermaid
flowchart TD
    Caller[Caller / PSTN] --> Twilio[Twilio Programmable Voice]
    Twilio -->|POST /twiml| API[FastAPI application]
    API -->|TwiML / Conversation Relay| Twilio
    Twilio <-->|Signed WebSocket /ws| API
    API --> Classifier[Deterministic question classifier]
    API <-->|Active call state + TTL| Redis[(Redis)]
    API -->|Calls, turns, flags, endings, SMS ledger| Postgres[(PostgreSQL)]
    API -->|Recent caller and Broker dialogue only| Broker[ADK Gemini Broker]
    API -->|After ending is locked| Debrief[ADK Gemini Debrief agent]
    API -->|Checklist SMS| Messaging[Twilio Messaging]
    Messaging --> Caller
    Browser[React / Vite browser app] <-->|Same-origin pages and protected API| API
```

| Component | Responsibility |
|---|---|
| Twilio Programmable Voice | Receives the phone call and invokes the voice webhook. |
| Twilio Conversation Relay | Handles live speech recognition, speech synthesis, turn-taking, interruptions and WebSocket reconnection. |
| FastAPI | Verifies Twilio requests, orchestrates the call, applies the state machine, serves the web app and exposes the dashboard API. |
| Deterministic classifier and ending service | Detect caller question categories and lock outcomes. The LLM is not the scoring authority. |
| ADK Broker agent | Generates short, in-character answers through Gemini. It is not given the hidden flag score. |
| ADK Debrief agent | Explains caught and missed checks through Gemini after an outcome is locked. |
| Redis | Stores active call state with a configurable TTL; production fails closed if Redis is unavailable. |
| PostgreSQL | Stores call metadata, transcript turns, red flags, endings and the SMS delivery ledger. |
| Twilio Messaging | Attempts the end-of-call checklist and reports provider delivery status through a signed callback. |
| React / Vite | Serves the public educational pages and protected operational dashboard. |

### Important implementation details

- Twilio HTTP webhooks and WebSocket handshakes are signature-validated.
- Only completed Conversation Relay prompts (`last=true`) are scored; partial
  transcript fragments are ignored.
- The Broker and debrief are separate Google ADK `LlmAgent`s with different prompts and responsibilities. Each request uses a temporary ADK session, deleted after generation; Redis remains the source of truth for live call state.
- ADK generates text only. Twilio Conversation Relay continues to handle speech recognition, speech synthesis, turn-taking and caller interruption.
- The eight warning-sign flags and four endings remain deterministic Python logic; no scoring, legal judgement or payment decision is delegated to an LLM.
- Gemini calls have bounded timeouts and deterministic fallbacks.
- The SMS ledger uses a unique call/ending reservation. An uncertain provider
  result is not retried blindly.
- Production active-call state is Redis-backed; in-memory fallback is local
  development only.
- Administrator access uses a signed session in an HttpOnly, SameSite=Strict
  cookie (Secure in production). Dashboard responses mask caller phone numbers.
- Application retention defaults to 90 days for call records and related SMS
  records. Redis active-call state has a separate one-hour default TTL. Provider
  retention is governed by the provider's own terms and settings.
- The application does not implement raw audio recording. Twilio still processes
  the live call to provide the voice service.

## Technology

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Pydantic, Uvicorn |
| ORM and migrations | SQLAlchemy 2, Alembic |
| Durable database | PostgreSQL 16 |
| Active session state | Redis 7 |
| Voice | Twilio Programmable Voice and Conversation Relay |
| Messaging | Twilio Messaging |
| AI | Google Agent Development Kit (`LlmAgent`, `InMemoryRunner`) with Gemini; `google-adk` pinned at 2.17.1; model configurable with `GEMINI_MODEL` |
| Frontend | React 18, JSX, Vite 8, Tailwind CSS, React Router, Zustand, Axios, Recharts, Lucide |
| Security / operational | Twilio signature verification, rate limits, HttpOnly dashboard cookie, structured logs, configurable retention |
| Packaging | Multi-stage Docker build and Docker Compose |
| Hosting target | Render Blueprint in the Frankfurt region |

## Hackathon requirements — judge and submission reference

**Event:** [Twilio Voice AI Hackathon](https://twilio.devpost.com/)  
**Track:** **Track 2 — The Voice-First NPC**  
**Official rules:** [twilio.devpost.com/rules](https://twilio.devpost.com/rules)  
**Official schedule:** [twilio.devpost.com/details/dates](https://twilio.devpost.com/details/dates)

Track 2 asks entrants to bring a distinct persona or fictional entity to life
on a real-time phone call, reacting to the caller's speech and backed by AI.
The supported voice stacks named by the event are Conversation Relay, Agent
Connect (recommended), Media Streams and Elastic SIP Trunking. This project
uses Conversation Relay.

### What the submission must contain

| Official requirement | What must be present in the Devpost submission |
|---|---|
| A functioning real-time voice project | A working phone agent that functions as described and demonstrated. |
| Text description | What the project does, who it serves and how Twilio is used. |
| Public source repository | GitHub, GitLab or Bitbucket repository with source, assets, instructions and an open-source licence visible on the repository page. |
| Demo video | Less than three minutes, showing the project functioning on its intended device; public on YouTube, with its URL in Devpost. |
| Judge testing access | Phone number to dial, or a hosted trigger/link that initiates an outbound call. If an app is behind a login, provide test credentials. |
| Availability for judges | Free access without restrictions through the end of the judging period. |
| Architecture diagram | Optional. |
| Language | Submission materials in English, or accompanied by English translations. |

A local test, CI result or screenshot is not a substitute for the real phone
number or outbound-call trigger required by the rules. The demo video must
show a live call working within its opening 10–15 seconds. Do not use
copyrighted music or third-party material without permission.

### How judging works

The official rules describe a Stage One pass/fail review for theme fit and
reasonable use of the required Twilio API/SDK. Submissions that pass are
evaluated against five equally weighted criteria:

1. **Technological Implementation** — Twilio voice stack, real-time speech,
   interruptions, latency, working code and AI integration.
2. **Design** — natural call, coherent turn-taking, fitting voice and graceful
   error handling.
3. **Potential Impact** — a clear problem and audience, with a demo that proves
   the experience delivers on its promise.
4. **Innovation / Idea** — a distinct concept beyond an ordinary phone support
   bot or chatbot.
5. **Presentation** — a clear end-to-end live demo explaining what it does, who
   it is for and how Twilio powers it.

### Published schedule

- **Submission closes:** January 25, 2027 at 5:00 PM Pacific Time.
- **Judging:** February 4–16, 2027.
- **Winners announced:** February 19, 2027 at 2:00 PM Pacific Time.

The official Devpost rules and schedule pages are authoritative if dates or
requirements change. The full submission checklist and video plan are in
[docs/hackathon/requirements.md](docs/hackathon/requirements.md) and
[docs/hackathon/demo-script.md](docs/hackathon/demo-script.md).

## Run locally

### Requirements

- Docker Desktop with Docker Compose, or Python 3.11+ and Node.js 22+.
- A copy of the repository.

### Start the complete local stack

PowerShell:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

macOS / Linux:

```bash
cp .env.example .env
docker compose up --build
```

The app is served at [http://localhost:8000/debrief](http://localhost:8000/debrief).
Health endpoints are:

- `GET /healthz` — process health.
- `GET /readyz` — database and Redis readiness.

The Compose configuration supplies local PostgreSQL and Redis. For local use,
you can leave Twilio and Google credentials blank; the Broker uses deterministic
fallback dialogue. This gives a local UI/backend demonstration, **not a real
telephone call**.

### Configure the administrator dashboard

Generate a password hash using the helper (the password is entered
interactively and is not written to disk):

```bash
python backend/scripts/hash_password.py
```

Set `ADMIN_EMAIL` and the generated `ADMIN_PASSWORD_HASH` in the root
`.env`, then restart the API. There is no public registration route. The
dashboard is available at `/login`.

### Run backend tests and checks

With PostgreSQL and Redis available, from the repository root:

```bash
cd backend
python -m pip install -e ".[dev]"
ruff check app tests scripts
ruff format --check app tests scripts
alembic upgrade head
pytest -q
```

Build the frontend:

```bash
cd frontend
npm ci
npm run build
```

Validate the Docker setup:

```bash
cd ..
cp .env.example .env
docker compose config --quiet
docker build --tag ask-for-the-title:local .
```

GitHub Actions runs these checks on Python 3.11 and 3.12, builds the frontend
with Node.js 22, validates PostgreSQL migrations and builds the production
Docker image. See [docs/operations/validation.md](docs/operations/validation.md).

### Development utilities

- `python scripts/seed_calls.py` — insert synthetic dashboard records for local
  presentation. It refuses to run in production; synthetic data is not real
  caller activity.
- `python scripts/load-test.py --base-url http://localhost:8000 --concurrency 20`
  — exercise concurrent WebSocket sessions against a test deployment. This is a
  protocol simulation, **not** a test of 20 real Twilio/PSTN calls, carrier
  behaviour or real SMS delivery.
- From the backend directory, `python scripts/cleanup_retention.py` — run
  application retention cleanup once.

## API and web routes

| Route | Purpose | Access |
|---|---|---|
| `POST /twiml` | Twilio incoming voice webhook; returns Conversation Relay TwiML. | Twilio signature required in production. |
| `WS /ws` | Conversation Relay live session. | Twilio signed handshake in production. |
| `POST /voice/action` | Signed Conversation Relay completion callback. | Twilio signature required. |
| `POST /twilio/sms/status` | Signed Twilio SMS delivery-status callback. | Twilio signature required. |
| `GET /healthz` | Process health. | Public. |
| `GET /readyz` | PostgreSQL and Redis readiness. | Public. |
| `GET /debrief`, `/endings`, `/privacy`, `/terms`, `/cookies`, `/contact` | Public learning and legal pages. | Public. |
| `POST /api/auth/token`, `GET /api/auth/session`, `POST /api/auth/logout` | Administrator session. | Login / session cookie. |
| `GET /api/calls`, `GET /api/calls/{id}`, `GET /api/endings`, `GET /api/dashboard/summary` | Operational call log and analytics. | Administrator only. |

## Deployment and current submission readiness

The repository includes a Render Blueprint at [render.yaml](render.yaml). It
describes a single Docker web service, PostgreSQL database and Key Value store
in Frankfurt, all on Render's **Free** compute plan for trial deployment. The
service uses `/readyz` for health checks, runs Alembic migrations in the container entrypoint before Uvicorn starts (compatible with Render Free), derives its public origin from `RENDER_EXTERNAL_URL`, and listens on
Render's `PORT`.

**The free Blueprint is prepared but not deployed.** This profile is for
short-lived testing only: the web service sleeps after 15 minutes without
traffic, free PostgreSQL expires after 30 days, and free Key Value is
memory-only. It is not an always-on or durable production environment. Follow
[the Render free deployment guide](docs/operations/render-deployment.md) before
creating the resources. Twilio and Google API usage can incur separate
provider charges even when Render hosting is free.

| Submission item | Current state |
|---|---|
| Public repository | Ready. |
| MIT licence at repository root | Ready. |
| Judge-facing project description and architecture | Documented here. |
| Local application and automated CI | Implemented; see CI status above. |
| Render Blueprint | Free-tier configuration committed; resources not yet provisioned. |
| Live phone number / outbound-call trigger | Not configured. |
| Real call, reconnect and handset SMS verification | Not completed. |
| Public YouTube demo under three minutes | Not recorded/uploaded. |
| Judge test access and credentials | Not ready until a live deployment and phone trigger exist. |
| Operator legal identity and privacy/security contact | Must be supplied before broad public launch. |
| Approved retention period | Operator decision required; default is 90 days. |

No live call, SMS delivery, measured latency, 20-call PSTN benchmark or public
deployment is claimed by this repository. Complete the items above before
submitting it as a working live phone experience.

See [docs/operations/render-deployment.md](docs/operations/render-deployment.md),
[docs/operations/deployment.md](docs/operations/deployment.md), [docs/operations/twilio-setup.md](docs/operations/twilio-setup.md)
and [docs/hackathon/requirements.md](docs/hackathon/requirements.md).

## Project documentation

- [Architecture](docs/product/architecture.md)
- [Call flow](docs/product/flow.md)
- [Broker character and prompts](docs/product/character.md)
- [Eight red flags](docs/product/red-flags.md)
- [Four endings](docs/product/endings.md)
- [Twilio setup](docs/operations/twilio-setup.md)
- [Deployment](docs/operations/deployment.md)
- [Render free deployment and setup guide](docs/operations/render-deployment.md)
- [Security hardening](docs/operations/hardening.md)
- [Data retention](docs/operations/retention.md)
- [Load-test methodology](docs/operations/load-test.md)
- [Validation evidence and limitations](docs/operations/validation.md)
- [Hackathon rules and judging checklist](docs/hackathon/requirements.md)
- [Demo video plan](docs/hackathon/demo-script.md)
- [Devpost case-study draft](docs/hackathon/submission-story.md)
- [Design and technical decisions](docs/engineering/decisions.md)
- [Problems found and fixes](docs/engineering/problems.md)
- [Outstanding work](docs/engineering/backlog.md)
- [Credits](docs/engineering/credits.md)

## Licence

MIT — see [LICENSE](LICENSE).
