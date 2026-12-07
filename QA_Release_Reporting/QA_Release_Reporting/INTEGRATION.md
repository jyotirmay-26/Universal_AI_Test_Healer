# Optional routing instructions

Append the following paragraph to the root AGENTS.md, CLAUDE.md or GEMINI.md used by your coding agent. Do not replace existing instructions.

## QA release reporting
When I request QA release documents, UAT sign-off, test summary, RTM, defects, execution, release notes, automation/code coverage, risk or performance reports, read skills/qa-release-reporting/SKILL.md and its reporting.yml. Generate all 9 visual PDF reports, one combined PDF and detailed Markdown/CSV companions unless I request only specific ones. Use actual current-build test evidence, disclose missing data, preserve approvals and write files in qa-release-reports/. Default to REPORT_ONLY. For an explicit test-and-heal request, follow Universal_AI_Test_Healer/docs/SKILL.md and config/healer.yml first, honor APPROVAL_REQUIRED for patches, then generate release reports. Never compromise assertions, API validations, business logic, CI test status or approval integrity. Never fabricate or submit approvals.

If the healer lives elsewhere, change the healer paths in this paragraph to match your repository. An explicit prompt referencing the skill works without changing any agent instruction file.

Use the supplied PDF layout, create report_data.json from actual evidence, and run render_reports.py as instructed in SKILL.md. Verify the PDF output; never use sample data for a real release.
