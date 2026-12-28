# Devpost project description — working draft

> Replace the bracketed testing details with real deployment information before
> submitting. Do not add invented personal anecdotes, impact statistics,
> phone calls, messages or performance metrics.

## Inspiration

A land purchase can involve more than reviewing documents. A buyer may also
face a persuasive seller, urgency, incomplete answers and pressure to commit
before independent checks are complete. A first-time buyer may not know which
questions to ask or how to respond when a broker deflects.

Ask for the Title turns that conversation into a practice exercise. Instead of
reading a static checklist, the caller has to ask the questions while a
fictional broker tries to keep the sale moving.

## What it does

The caller reaches a fictional land broker offering a plot in Namugongo. The
Broker speaks naturally through Twilio Conversation Relay. The caller can ask
questions, interrupt, challenge the story or walk away.

The backend classifies completed caller turns using eight deterministic
warning-sign categories: title availability, survey and boundaries, seller
identity, suspiciously low pricing, urgency pressure, site visit, safe payment
and the seller's presence. A separate ending service locks one of four
outcomes. The Broker does not receive the hidden score. After the outcome is
locked, a separate debrief agent explains what the caller checked and what
still deserves independent verification. A checklist SMS is then attempted.

## How we built it

Twilio Programmable Voice and Conversation Relay provide the live phone path,
speech recognition, speech synthesis, turn-taking and interruption events.
FastAPI coordinates the conversation and validates Twilio signatures.
PostgreSQL stores durable call records, conversation turns, red flags, endings
and the SMS delivery ledger. Redis stores active session state so it can be
recovered after an application restart.

Google Gemini generates in-character Broker dialogue and a separate
out-of-character debrief. Deterministic Python rules, not the language model,
decide which warning-sign categories have been raised and which ending applies.
The React/Vite website presents the educational outcomes and checklist; the
protected administrator dashboard provides operational call records and
aggregate views.

## Challenges

The central design challenge was separating the believable character from the
educational scoring. If the Broker knew which checks the caller had passed, the
role-play would reveal its own lesson too early. The implementation therefore
keeps scoring out of the Broker's prompt and only invokes the debrief after an
ending is locked.

Another challenge is interruption and recovery. Callers may interrupt the
Broker or lose the WebSocket connection. The service processes completed
transcript turns, persists active state in Redis, and can restore a session
when Conversation Relay reconnects.

SMS delivery has a separate idempotency ledger. When a provider result is
ambiguous, the application records an unknown state rather than blindly
retrying and risking a duplicate message.

## What we learned

A voice role-play makes the caller practise the questions instead of merely
reading them. The interaction also makes an important boundary visible:
automated scoring can teach people what to verify, but it cannot verify the
actual title, land boundaries, owner or legality of a real transaction.

## Built with

Twilio Programmable Voice, Twilio Conversation Relay, Twilio Messaging,
Python, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL, Redis, Google
Gemini, React, Vite, Tailwind CSS and Docker.

## Testing the project

**Phone number or outbound-call trigger:** [add the live number or test trigger]

**Public demonstration video:** [add the public YouTube URL]

**Public source code:** https://github.com/PerezChris99/Ask-for-the-title

The production phone path, real SMS delivery and judge access must be verified
and configured before this draft is submitted.
