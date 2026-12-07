# Tricentis Smoke Tests — AI Test Healer Example Target

This pytest + Playwright suite is the **example application test project** for the Universal AI Test Healer Agent in the repository root. The tests provide real execution and failure evidence for an SDET-led healing workflow; they do not themselves implement the healer.

The root [`SKILL.md`](../SKILL.md) and [`healer.yml`](../healer.yml) describe the agent workflow and its approval policy. The current configuration requires approval before a fix is applied and protects assertions, expected responses, security validations, and business logic.

## Suite overview

- **20 test case IDs:** `TC01`–`TC20`
- **22 pytest items** with the current parameterization and Chromium configuration
- **Coverage:** page load, header, hero, sub-navigation, challenges, solutions, resources, CTA, footer, localization, and responsive layout
- **Framework:** pytest + synchronous Playwright Python
- **Page objects:** `pages/`
- **Tests:** `tests/`
- **Target:** `https://www.tricentis.com/solutions/test-automation`

## Setup and run

Use Python 3.12 and Chromium to match GitHub Actions. From the repository root:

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

For Windows CMD, Git Bash, and additional CI/CD setup instructions, see the [SDET CI/CD runbook](../Universal_AI_Test_Healer_Final_v1.0/SDET_CI_CD_GitHub_Actions_Guide.md).

Focused runs:

```bash
python -m pytest tests/test_header.py -v --browser chromium
python -m pytest tests/test_localization.py -v --browser chromium
```

`pytest-xdist` is optional and is not included in `requirements.txt`; install it separately before using `pytest -m smoke -n 4`.

## Reports

The pytest configuration writes timestamped HTML reports to the repository-root `reports/` folder (one level above this project directory). The reports include final screenshots, captured logs, and failure details. Test execution logs are written to `test_run.log` in this directory.

The [GitHub Actions workflow](../.github/workflows/smoke-tests.yml) runs the suite on pushes, pull requests, and manual dispatch. It executes pytest only; AI diagnosis and patch approval are separate healer workflow steps.
