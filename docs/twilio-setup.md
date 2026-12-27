# Twilio setup

1. Create or use a Twilio account and purchase a voice-capable number.
2. In Twilio Console, enable the Predictive and Generative AI/ML Features
   Addendum required for Conversation Relay.
3. Deploy the backend behind a public HTTPS URL and WSS WebSocket endpoint.
4. Set the phone number Voice webhook to `POST https://YOUR_DOMAIN/twiml`.
5. Configure environment values from the root `.env.example`.
6. Validate calls using the real Twilio signature; do not disable validation in
   production.
7. Confirm Conversation Relay is enabled for the account before testing.

The webhook and WebSocket routes are not considered production-ready until a
real Twilio call has been tested with the deployed domain and account.
