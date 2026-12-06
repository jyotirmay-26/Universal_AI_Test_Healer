# Failure classification

Choose one primary category and note any secondary causes. Evidence is mandatory; a timeout or assertion message alone is not proof of an automation defect.

| Category | Examples | Decision |
|---|---|---|
| AUTOMATION_LOCATOR | Changed test ID, obsolete selector, wrong frame, stale handle | Propose only if same intended element is established |
| AUTOMATION_SYNC | Missing condition-based wait, timing race in automation | Propose a bounded condition-based correction; do not hide slow/broken application |
| AUTOMATION_FRAMEWORK | Incorrect fixture scope, broken page-object method, wrong serialization in client | Propose a minimal correction supported by evidence |
| AUTOMATION_DATA_SETUP | Test fixture fails to meet documented prerequisites | Propose setup correction only; preserve expected business outcomes |
| APPLICATION | Wrong output, unexpected 5xx, functional regression, missing target, UI action blocked by product behavior | Report, do not heal |
| CONTRACT_OR_SECURITY | Schema/status mismatch, invalid authorization, TLS failure, changed business contract | Report; require authoritative decision; never weaken checks |
| ENVIRONMENT | Missing browser, invalid environment URL, service outage, unavailable credentials, dependency incompatibility | Report; suggest separate authorized setup work |
| FLAKY_OR_UNKNOWN | Non-reproducible, inconsistent results or insufficient information | Investigate; no speculative patch |

## Required evidence
- Test identifier, original error and relevant stack location.
- Observed UI state or redacted request/response facts.
- Known intended behavior from existing test, requirement or authoritative contract.
- Why the issue is caused by test implementation rather than application behavior.
- Risks and verification plan.

Never convert an unexpected product failure into an automation issue simply because a selector or API assertion can be changed. If evidence is ambiguous, classify as FLAKY_OR_UNKNOWN and stop or request specific evidence.
