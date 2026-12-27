# Architecture

The runtime separates four concerns:

1. Twilio Conversation Relay handles telephony audio, transcription, synthesis
   and interruption events.
2. FastAPI coordinates call state, deterministic classification, model calls,
   persistence and messaging.
3. Redis stores resumable session state; PostgreSQL stores durable call records.
4. React presents the debrief, public learning content and authenticated analytics.

The Broker prompt never receives the score or red-flag list. The debrief agent
is a separate service and only runs after an ending is locked.
