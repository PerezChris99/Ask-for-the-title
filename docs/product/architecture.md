# Architecture

The application is divided into four main runtime areas:

1. **Twilio Conversation Relay** handles the phone connection, speech
   recognition, speech synthesis, interrupt messages and WebSocket reconnect.
2. **FastAPI** coordinates the call, validates Twilio signatures, classifies
   caller turns, invokes Google ADK agents for Broker and debrief text, and
   sends SMS.
3. **Redis and PostgreSQL** provide resumable active call state and durable
   records. Redis is mandatory in production; its state is the source of truth
   for the telephone conversation.
4. **React/Vite** provides the public debrief/learning pages and a protected
   administrator dashboard. Vite builds into the FastAPI static directory.

## AI execution boundary

The application defines two separate Google ADK `LlmAgent` instances:

- **Broker:** receives only the recent caller/Broker dialogue and the fictional
  character instruction. It never receives hidden flag values, the score or
  the ending decision.
- **Debrief:** runs only after the deterministic ending has been locked. It
  receives a structured summary of caught and missed checks, not the raw call
  transcript.

Each agent is executed through an ADK `InMemoryRunner` using a short-lived
session. The adapter deletes that session after each request, including
timeouts and errors. This session is execution plumbing only: Redis continues
to own active call state and reconnect recovery, while PostgreSQL stores
durable records. The system does not persist or rely on ADK's in-memory
conversation history.

Twilio Conversation Relay remains responsible for speech recognition,
speech synthesis, turn-taking and interruption. ADK generates text only.
Deterministic Python services continue to classify the eight warning-sign
categories and choose the ending; neither task is delegated to an LLM.

This is intentionally not a multi-agent workflow. The Broker and debrief have
fixed, isolated responsibilities, and the current experience does not need
agent delegation, external tools, retrieval or autonomous actions. ADK provides
a consistent agent execution boundary and a path to evaluation and future
orchestration without moving safety-critical decisions into the model.

## Trust boundaries

- Twilio HTTP webhooks and WebSocket handshakes are validated using
  `X-Twilio-Signature`.
- The public browser receives no transcript, caller number or per-call flag
  data in the debrief route.
- Dashboard APIs require the administrator's signed JWT cookie.
- Call numbers are masked in dashboard responses.
- The retention worker deletes application records after the configured
  retention interval.
- ADK receives only the minimum text context required for the active generation
  task. The hidden score is not sent to the Broker.
