# REST API testing — Python Requests playbook

Inspect the test-owned API client, fixtures, requests metadata, redacted response, schema assertions and authoritative API contract. Use existing client conventions.

- Client defects: wrong serialization, request construction, documented endpoint parameter, header or fixture may be repairable only with contract evidence.
- Unexpected status, schema or business result: keep assertions intact. Report contract or application discrepancy instead of changing the expected outcome.
- Authentication/authorization: distinguish expired test credentials or misconfiguration from genuine access-control failure. Never bypass auth or reveal tokens.
- Network timeouts, TLS, DNS, 5xx, rate limits or outage: investigate environmental/service signals. Do not suppress TLS checks, retry blindly or classify these as healable by default.
- Test data: verify documented prerequisites; do not change expected values simply to match actual results.
- Never replay POST/PATCH/DELETE or any action with uncertain side effects unless explicitly authorized and the test environment and reset/idempotency conditions are verified. Even GET can have side effects; verify test safety.
- Never copy passwords, API keys, cookies, bearer tokens, personal data or secrets into reports. Keep only necessary sanitized facts.
- Verify the same intended contract and business assertions plus related endpoints/tests when safe.
