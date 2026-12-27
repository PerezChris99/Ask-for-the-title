# Render deployment

The repository includes a Render Blueprint at the root (`render.yaml`). It
describes one Docker web service, a private persistent Key Value store, and
PostgreSQL in the Frankfurt region. The web service deploys only after its
linked CI checks pass and uses `/readyz` for its health check.

## Resource profile

The Blueprint requests paid plans rather than free instances:

- Web service: 1 CPU / 2 GB.
- PostgreSQL: 0.5 CPU / 1 GB, 15 GB disk.
- Key Value: 256 MB with journal/snapshot persistence.

This is an initial single-instance staging/production profile, not a measured
20-call capacity guarantee. The staging load test must determine whether the
API, database and cache should be scaled. Review the Render Blueprint plan
for the current resource charges before applying it.

Free Render instances are not suitable for this workload: free web services
can spin down after inactivity, free PostgreSQL expires after 30 days, and
free Key Value does not persist data across restarts. See
https://render.com/docs/free.

## Required manual values

Render generates `JWT_SECRET` and wires PostgreSQL and Redis connection
strings automatically. The following values are intentionally not stored in
Git and must be entered through the Render Blueprint setup or service
Environment page:

- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_PHONE_NUMBER` (E.164 format)
- `GOOGLE_API_KEY`
- `ADMIN_EMAIL`
- `ADMIN_PASSWORD_HASH`
- `CALL_RETENTION_DAYS` (requires operator approval)

The application refuses to start in production while Twilio, Google, admin
credentials, HTTPS base URL, JWT secret or managed database configuration is
missing. Generate the admin password hash with
`python backend/scripts_hash_password.py`; do not put a plaintext password
in the repository or Blueprint.

The Render workspace must have Git deployment credentials that can access
this private GitHub repository. The Blueprint is configured for Frankfurt to
keep the web service and datastores together; the hostname and TLS are supplied
by Render. Add a custom domain only after its owner and DNS are confirmed.

## Apply sequence

1. Create the Blueprint from this repository's `main` branch and review the
   proposed resource plan and charges.
2. Supply the required manual secrets securely in Render.
3. Approve the first sync only after reviewing the plan and completing all
   required values.
4. Wait for the web service to deploy and pass `/readyz`.
5. Configure the Twilio voice webhook as
   `POST https://<render-host>/twiml`; verify the generated Conversation
   Relay WebSocket URL and SMS status callback in a live test.
6. Run the real voice, reconnect, SMS, Gemini and 20-concurrent-call staging
   tests. CI alone does not verify these external integrations.

The connected Render workspace currently has no services, databases, or Key
Value instances for this application. Creating the Blueprint only plans the
resources; it does not provision or charge for them until the initial sync is
approved.
