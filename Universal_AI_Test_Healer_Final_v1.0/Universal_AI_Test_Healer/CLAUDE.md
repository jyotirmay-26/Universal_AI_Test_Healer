# Universal AI Test Healer — repository instructions

Supported frameworks: Selenium + Python, Playwright + Python (Sync and Async), PyTest, REST API testing with Python Requests.

When the user asks to diagnose, heal or verify test failures:
1. Read Universal_AI_Test_Healer/docs/SKILL.md and Universal_AI_Test_Healer/config/healer.yml before operating. Optionally use Universal_AI_Test_Healer/config/project.yml when present; do not assume values.
2. Follow the matching playbook under Universal_AI_Test_Healer/docs/frameworks/ and the failure classification guidance.
3. Read the effective mode (packaged default APPROVAL_REQUIRED; missing or ambiguous policy defaults to REPORT_ONLY); actual edits require APPROVAL_REQUIRED and explicit approval of the exact proposed patch. Never weaken assertions or API contracts, bypass security or mask application defects.
4. Use only the existing approved local test environment and preserve user changes. Never transmit secrets or commit/push automatically.
5. Report observed evidence and verification results; stop if required files, permissions, context or evidence are missing.

These instructions apply only to healer requests. Follow existing repository rules and host permissions. For unrelated tasks, continue normal repository workflows.
