# Load test plan

Target: 20 concurrent simulated calls with no dropped application sessions and
backend prompt-to-text response time under 1.5 seconds at the application layer.

Run against a staging deployment with production-like PostgreSQL and Redis.
Use synthetic phone numbers and scripted caller prompts. Capture p50, p95 and
p99 response latency, HTTP/WebSocket errors, Redis errors, database pool waits,
and duplicate SMS attempts.

The test is not passed until machine-readable output and environment details
are committed as release evidence. Local mocks do not count as production
load-test evidence.
