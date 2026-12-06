# Ready-to-use prompts

Use in your AI coding agent opened at the automation repository root. These prompts reference Universal_AI_Test_Healer/docs/SKILL.md and the package configuration. Replace the bracketed placeholders before sending. Use one prompt at a time.

For the single short activation prompt see START_AGENT.md. To perform only diagnosis in APPROVAL_REQUIRED, explicitly request no edits; this is a narrower scope than the configured policy.

## 1. Project discovery
Act as a senior SDET. Read Universal_AI_Test_Healer/docs/SKILL.md and Universal_AI_Test_Healer/config/healer.yml. Inspect this existing Python automation repository in read-only mode. Identify frameworks, test runner, existing virtual environment, page objects, API clients, fixtures and test report locations. Identify the documented safe local test command. Do not run tests or modify files yet. Provide a brief project map and list any missing information.

## 2. Diagnose one failure
Read the healer instructions and effective configuration. Analyze [test ID or failure report] in REPORT_ONLY mode. Use the relevant framework playbook and failure classification. If a local rerun is safe and authorized, reproduce only the selected test within the configured budget. Explain the failure, evidence, classification and minimal proposed patch. Preserve assertions and test intent. Do not edit files.

## 3. Diagnose multiple failures
Read the healer instructions. Review [failed-test report or test selection] in REPORT_ONLY mode. Group failures by shared root cause, separate automation defects from application/environment issues, and prioritize the smallest shared repair. Do not rerun unsafe operations, edit files or invent evidence. Report each failed test and proposed verification scope.

## 4. Approve one patch
Use this only when the policy is APPROVAL_REQUIRED and after reviewing the exact proposal:
I approve only the proposed changes to [specific files and exact change]. Apply that patch while preserving all assertions and existing project conventions. Rerun the affected test and safe related tests. Report actual results and rollback instructions. Do not make unrelated changes, commit or push.

## 5. Verify only
Review the current diff and the proposed fix for [test ID]. Verify that the assertions, contract, intended element, scope and test data semantics are preserved. Execute only the authorized safe targeted tests and report observed results. Do not edit code or rerun unsafe requests.

## 6. Create healing report
Create a redacted Markdown report using Universal_AI_Test_Healer/docs/REPORT_TEMPLATE.md and the actual evidence from this session. Write it under healer-reports/ using a new filename. Record classifications, changed files, actual commands/results, unverified items and residual risks. Do not modify tests.
