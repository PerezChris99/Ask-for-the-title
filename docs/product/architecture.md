# Architecture

The application is divided into four main runtime areas:

1. **Twilio Conversation Relay** handles the phone connection, speech
   recognition, speech synthesis, interrupt messages and WebSocket reconnect.
2. **FastAPI** coordinates the call, validates Twilio signatures, classifies
   caller turns, calls Gemini for Broker and debrief text, and sends SMS.
3. **Redis and PostgreSQL** provide resumable active call state and durable
   records. Redis is mandatory in production; the in-memory session fallback
   exists only for local development.
4. **React/Vite** provides the public debrief/learning pages and a protected
   administrator dashboard. Vite builds into the FastAPI static directory.

The Broker and debrief are separate Gemini calls with separate prompts. The
Broker never receives the hidden score. Ending logic is a pure deterministic
service and does not call an LLM.

## Trust boundaries

- Twilio HTTP webhooks and WebSocket handshakes are validated using
  `X-Twilio-Signature`.
- The public browser receives no transcript, caller number or per-call flag
  data in the debrief route.
- Dashboard APIs require the administrator's signed JWT cookie.
- Call numbers are masked in dashboard responses.
- The retention worker deletes application records after the configured
  retention interval.
