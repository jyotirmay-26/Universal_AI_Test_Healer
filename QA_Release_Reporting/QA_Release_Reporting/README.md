# QA Release Reporting Add-on
Standalone prompt-driven add-on for Universal AI Test Healer (or another Python QA project).

## Installation
1. Extract this ZIP.
2. Copy the entire skills/qa-release-reporting folder into your test repository's skills/ folder. Create skills/ if needed. Keep the file name SKILL.md uppercase.
3. Keep your existing Universal_AI_Test_Healer/docs/SKILL.md and config/healer.yml unchanged. The new skill handles release reporting only.
4. In your repository-level AGENTS.md (Codex), CLAUDE.md (Claude Code) or GEMINI.md (Gemini CLI), add the routing paragraph from INTEGRATION.md. Do not overwrite existing instructions. If your files are in a different directory, adjust the relative skill path.
5. Open the repository in an AI coding agent with local file access and paste a prompt from PROMPTS.md.

For a browser chat without local workspace access, upload SKILL.md and the relevant sanitized evidence files and request a reporting pack. A chat subscription alone does not grant filesystem/CI access or execute this skill automatically.

## What the add-on creates

1. Test Summary Report (TSR)
2. Requirement Traceability Matrix (RTM)
3. Defect Summary Report
4. Test Execution Report
5. UAT Sign-Off
6. Release Notes
7. Automation & Code Coverage Matrix
8. Risk & Mitigation Matrix
9. Performance & Load Report

9 individual visual PDF reports, one combined PDF pack, 9 Markdown reports, 3 CSV matrices, a report_data.json input and an evidence manifest, under qa-release-reports/<release>-<build>/<run-id>/. It can produce an entire pack even if evidence is incomplete, but never invents results or sign-off.

For the report-only workflow, supply existing pytest/JUnit/Allure results, Jenkins or GitHub Actions metadata, requirements/defect exports, and relevant UAT/coverage/risk/performance evidence. No API key is required for local rendering. The bundled PDF renderer requires ReportLab (see requirements-pdf.txt inside the skill). If unavailable, install it only with your approval in the intended Python environment. The agent itself must have the necessary file-writing tools.

Default mode is REPORT_ONLY. The skill does not run tests, change code, submit sign-offs, send email or start scanners by itself. An explicit run-and-heal request uses your existing approved healer workflow; the reporting agent follows afterward.

## Visual PDF preview and generation
The PDF layout follows the supplied template: KPI cards, teal metric charts, process flows, evidence tables and decisions. The sample PDF and JSON under skills/qa-release-reporting/examples/ are clearly marked SAMPLE DATA. They are only for preview/testing.

The agent generates report_data.json from real evidence, then invokes the included renderer:
```shell
python skills/qa-release-reporting/render_reports.py --input "<run-output>/report_data.json" --output-dir "<run-output>/pdf"
```
On Windows use your project's Python executable. The renderer requires ReportLab; for an explicitly approved installation use `python -m pip install -r skills/qa-release-reporting/requirements-pdf.txt`. Do not run this automatically. The renderer only formats evidence; it does not test or heal code.

## CI usage
After the existing CI testing stage, make its current-build artifacts available to an authorized AI agent and use the reporting prompt with the build ID and artifact directory. Then archive the generated qa-release-reports folder using your existing pipeline artifact configuration; preserve the original test job status. For automatic headless reports your pipeline needs an explicitly configured AI execution step, with repository policies and restricted credentials. This add-on does not install a Jenkins plugin, modify a Jenkinsfile or configure a provider automatically. The healer's existing CI provider runner is not automatically a release reporting runner.
