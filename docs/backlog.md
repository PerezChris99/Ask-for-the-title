# Backlog

The table separates completed application work from items that require external
accounts, live infrastructure or operator decisions. "Code present" does not
mean a live provider has been tested.

| ID | Priority | Item | Current state | Re-entry condition |
|---|---|---|---|---|
| B-001 | P1 | Real Twilio call, reconnect and SMS handset validation. | Code present; not live-tested. | Twilio account, number and public HTTPS/WSS deployment exist. |
| B-002 | P1 | Benchmark Gemini response time and Broker/debrief quality. | Configurable model and bounded fallback present; not live-tested. | Google API key and deployed network path are available. |
| B-003 | P1 | 20-concurrent-call staging load run. | Protocol-level script present; no measured result. | Staging PostgreSQL/Redis and a public WSS endpoint are available. |
| B-004 | P1 | Confirm SMS status callback and real delivery receipt. | Signed callback endpoint and idempotency ledger present; not live-tested. | Twilio Messaging sender and credentials are configured. |
| B-005 | P1 | Publish operator legal identity and privacy/security contact. | Contact placeholder remains in legal pages. | Operator supplies the approved identity and disclosure address. |
| B-006 | P1 | Review and approve the 90-day retention period. | Automated deletion implemented; default is 90 days. | Operator confirms retention is suitable for the intended audience. |
| B-007 | P2 | Final production hosting, secrets, domain and managed database/cache configuration. | Docker build and Compose setup present. | Hosting accounts and production credentials are available. |
