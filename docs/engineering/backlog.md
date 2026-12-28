# Backlog and external acceptance gates

This list separates application code from tasks requiring real provider
accounts, a public staging deployment or operator decisions. "Code present"
does not mean a live provider has been tested.

| ID | Priority | Item | Current state | Re-entry condition |
|---|---|---|---|---|
| B-001 | P1 | Real Twilio call, interruption, reconnect and SMS handset validation. | Voice handlers, signatures, reconnect state and SMS ledger are implemented; not live-tested. | Provision a Twilio number and deploy public HTTPS/WSS service. |
| B-002 | P1 | Benchmark Gemini response time and Broker/debrief quality. | Configurable model, bounded timeout and fallback are present; no production measurements. | Supply Google API key and test from deployed network path. |
| B-003 | P1 | 20-concurrent-call staging run. | Script simulates concurrent Relay WebSocket sessions; it is not a 20-call PSTN benchmark. | Deploy staging PostgreSQL/Redis and perform a real provider load test within account limits. |
| B-004 | P1 | Confirm SMS status callback and real delivery receipt. | Signed callback and idempotency ledger are implemented; no handset delivery has been verified. | Configure Twilio Messaging and test a real recipient handset. |
| B-005 | P1 | Publish operator legal identity and privacy/security contact. | Legal pages explicitly state the operator contact is not configured. | Operator supplies and approves the identity and contact details. |
| B-006 | P1 | Approve the data-retention period. | Automated deletion is implemented; default is 90 days. | Operator confirms the period is appropriate for the intended audience and vendors. |
| B-007 | P1 | Provision Render resources and production secrets. | Blueprint committed; initial plan blocked by missing workspace payment information. No services or datastores exist yet. | Add billing, review the paid plan, provide required secrets and approve first sync. |
| B-008 | P1 | Complete hackathon testing access and public demo. | Phone number, public outbound-call trigger and public YouTube demo are not configured. | Finish live deployment and record the actual experience for judges. |
