# Ready-to-use prompts

## Generate all 9 reports (recommended)

Act as a Senior SDET and QA Release Reporting Agent. Follow skills/qa-release-reporting/SKILL.md and reporting.yml. Generate all 9 QA release deliverables as visual PDFs, a combined PDF pack and detailed Markdown/CSV companions from available current-build test evidence. Use REPORT_ONLY. Do not invent missing results or approvals. Save the files under qa-release-reports/ and provide the QA recommendation and evidence gaps.

## Run, heal and report

Act as a Senior SDET. Follow Universal_AI_Test_Healer/docs/SKILL.md and config/healer.yml. Detect the framework, execute existing tests in the approved local environment, analyze failures, obtain approval for each exact patch in APPROVAL_REQUIRED mode, and rerun affected tests. Then follow skills/qa-release-reporting/SKILL.md and reporting.yml to generate all 9 visual QA release PDFs, combined pack and detailed companions from actual baseline and verification evidence. Never weaken assertions, API validations or business logic. Do not send emails or authorize release.

## Current CI build only

Follow skills/qa-release-reporting/SKILL.md and reporting.yml. Generate all 9 visual PDF release deliverables and combined pack in REPORT_ONLY mode using only the artifacts for the selected Jenkins/GitHub Actions build and its confirmed environment. Preserve test failures, report evidence gaps and do not send email or deploy.

## Single deliverable

Follow skills/qa-release-reporting/SKILL.md and reporting.yml. Generate only the requested report from verified current-build evidence. Mark missing evidence and approvals clearly, and save the file.

Use the supplied PDF layout, create report_data.json from actual evidence, and run render_reports.py as instructed in SKILL.md. Verify the PDF output; never use sample data for a real release.
