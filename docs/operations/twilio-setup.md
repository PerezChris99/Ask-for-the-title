# Twilio setup

1. Create or use a Twilio account and purchase a voice-capable number.
2. In Twilio Console, enable the Predictive and Generative AI/ML Features
   Addendum required for Conversation Relay.
3. Deploy the backend behind a public HTTPS URL and WSS WebSocket endpoint.
4. Set the phone number's Voice webhook to
   `POST https://YOUR_DOMAIN/twiml`.
5. Configure the root environment values from `.env.example`.
6. Validate calls using the real Twilio signature; do not disable validation in
   production.
7. Confirm Conversation Relay is enabled for the account before testing.
8. Confirm Messaging is enabled for the number/sender and that the public SMS
   status callback `https://YOUR_DOMAIN/twilio/sms/status` can receive signed
   callbacks.

The application validates Twilio's HTTP webhook signatures and the initial
Conversation Relay WebSocket handshake. The TwiML enables
`applicationReconnect=true`; call state is restored from Redis after a
reconnection.

The call and SMS routes are not considered production-ready until real inbound
calls, interruptions, reconnects, checklist SMS delivery and status callbacks
have been verified with the deployed Twilio account.
