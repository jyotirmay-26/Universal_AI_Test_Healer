# Healing report template

Use this structure in chat by default; write a Markdown file only when requested.

## Summary
- Project/framework:
- Mode:
- Test target and environment:
- Status: PROPOSED / VERIFIED / UNVERIFIED / NON_HEALABLE / BLOCKED
- Classification:

## Original failure
- Test command / identifier:
- Observed error and result:
- Evidence references (redacted):
- Root cause and evidence:
- Why this is / is not safe to heal:

## Proposed or applied change
- Automation file and location:
- Minimal patch summary:
- Test intent and assertions preserved:
- Approval status:
- Risks / rollback plan:

## Verification
| Test or check | Command/identifier | Actual result | Evidence |
|---|---|---|---|
| Original baseline | | NOT RUN | |
| Failing test after approved patch | | NOT RUN | |
| Related regression tests | | NOT RUN | |
| Diff review | | NOT RUN | |

## Follow-up
- Remaining product defects / environment blockers:
- Unverified items:
- Files modified (none if report-only):
- Decision and next action:
