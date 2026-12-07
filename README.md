# Universal AI Test Healer Agent

This repository brings together the **Universal AI Test Healer Agent** workflow and a real pytest/Playwright smoke-test project used as its example target. The test project exercises the Tricentis Test Automation page; the healer instructions guide an SDET through failure analysis and safe, approval-gated automation fixes.

The healer is not an autonomous production deployment system. It must preserve assertions, expected behavior, security checks, and business logic. Proposed changes are reviewed before application when `approval_mode: required`.

## What is in this repository

| Component | Purpose |
|---|---|
| `SKILL.md` and `healer.yml` | Project-specific healer instructions and settings. The current policy requires approval and allows up to three healing attempts. |
| `Universal_AI_Test_Healer_Final_v1.0/Universal_AI_Test_Healer/` | Reusable agent instructions, framework playbooks, prompts, and optional CI diagnosis tooling. |
| `tricentis_smoke/` | Example pytest + Playwright application test suite and page objects. |
| `.github/workflows/smoke-tests.yml` | Runs the smoke tests on GitHub Actions. This workflow does **not** call the AI healer or apply AI-generated changes. |
| `healing_report.txt` | Text report from the latest documented healing session. |

## Example smoke-test project

The suite covers 20 test case IDs, `TC01`–`TC20`. With the current parameterization and Chromium configuration, pytest collects 22 test items. Coverage includes page load, header, hero, sub-navigation, challenges, solutions, resources, calls to action, footer, localization, and responsive layout.

- **Framework:** pytest + Playwright Python (sync)
- **Test location:** `tricentis_smoke/tests/`
- **Page objects:** `tricentis_smoke/pages/`
- **Target URL:** `https://www.tricentis.com/solutions/test-automation`
- **Test configuration:** `tricentis_smoke/pytest.ini`

## Run the smoke tests locally

Run commands from the `tricentis_smoke/` directory. Python 3.12 and Chromium match the current CI workflow.

### Linux or macOS

```bash
cd tricentis_smoke
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium  # Linux
python -m playwright install chromium              # macOS
python -m pytest tests/ -v --browser chromium
```

### Windows PowerShell

```powershell
Set-Location .\tricentis_smoke
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m pytest tests/ -v --browser chromium
```

Windows CMD and Git Bash commands, workflow configuration, line-by-line options, and CI troubleshooting are in the [SDET CI/CD runbook](Universal_AI_Test_Healer_Final_v1.0/SDET_CI_CD_GitHub_Actions_Guide.md).

Useful focused test commands (from `tricentis_smoke/`):

```bash
python -m pytest tests/test_header.py -v --browser chromium
python -m pytest tests/test_localization.py -v --browser chromium
```

## How the healer workflow works

1. Detect the existing framework and execute tests in the project's configured environment.
2. Analyze failure evidence and classify likely automation, application, or environment causes.
3. Propose only eligible automation fixes; do not weaken assertions or alter application behavior.
4. In the current `APPROVAL_REQUIRED` mode, wait for approval before applying a proposed patch.
5. Rerun affected tests and record fixes and unresolved failures in the healing report.

See [`healer.yml`](healer.yml) for the current approval mode, attempt limit, target URL, and protected change categories. The package's optional CI runner is report-only; it does not automatically apply patches.

## GitHub Actions behavior

The [smoke-test workflow](.github/workflows/smoke-tests.yml) starts on pushes, pull requests, or manual dispatch. It uses an Ubuntu runner with Python 3.12, installs requirements and Chromium, and runs:

```bash
python -m pytest tests/ -v --browser chromium
```

The pytest exit code determines the check result. The workflow uploads the timestamped HTML report and test log for diagnosis; it does not run the AI healer. Read the [SDET CI/CD runbook](Universal_AI_Test_Healer_Final_v1.0/SDET_CI_CD_GitHub_Actions_Guide.md) for branch protection, all workflow options with line numbers, and shell commands for different environments.

## Reports and deliverables

Pytest writes timestamped HTML reports to the repository-root `reports/` directory. The report includes screenshots, captured logs, and failure details. The workspace keeps the three most recent HTML reports.

- [SDET CI/CD runbook](Universal_AI_Test_Healer_Final_v1.0/SDET_CI_CD_GitHub_Actions_Guide.md)
- [SDET CI/CD presentation](SDET_CI_CD_GitHub_Actions.pptx)
- [Healing report](healing_report.txt)
