# SDET CI/CD Runbook: GitHub Actions, pytest, and Playwright

This runbook explains how to configure, run, and maintain the Tricentis smoke-test pipeline as an SDET. The existing GitHub Actions workflow is the action definition; do not create a second workflow for the same suite.

## 1. What runs automatically

The workflow is [`.github/workflows/smoke-tests.yml`](../.github/workflows/smoke-tests.yml).

- Every push to any branch triggers the workflow because `push:` has no branch filter.
- Pull requests trigger it through `pull_request:`.
- A user can start it from **GitHub → Actions → Tricentis Smoke Tests → Run workflow** using `workflow_dispatch`.
- The GitHub Actions runner executes the tests; a local `git push` does not run pytest on the developer's machine.
- A failing pytest command returns a non-zero exit code, which fails the job and displays a failed check on the commit or pull request.

## 2. Workflow settings, line by line

Line references below refer to the current workflow file.

| Lines | Setting | What it does |
|---|---|---|
| 1 | `name: Tricentis Smoke Tests` | Names the workflow in the Actions tab and status checks. |
| 3–6 | `on` | Starts a run for `push`, `pull_request`, or a manual `workflow_dispatch`. Empty push/PR configuration means the GitHub defaults apply; no branch filter is defined. |
| 8–9 | `permissions: contents: read` | Gives the workflow read-only repository content access. It cannot push commits or modify repository contents with this permission. |
| 11–12 | `jobs` / `smoke-tests` | Defines one job, with the job ID `smoke-tests`. |
| 13 | `runs-on: ubuntu-latest` | Selects a GitHub-hosted Ubuntu runner. This workflow does not currently run a Windows/macOS CI matrix. |
| 14 | `timeout-minutes: 40` | Stops the job if all its steps have not completed within 40 minutes. |
| 16–17 | `steps` / `actions/checkout@v4` | Checks out the triggering commit so test code and requirements are available to later steps. |
| 19–23 | `actions/setup-python@v5` | Installs Python 3.12, enables pip caching, and keys dependency cache invalidation from `tricentis_smoke/requirements.txt`. |
| 25–30 | Install dependencies | Runs from `tricentis_smoke`; upgrades pip, installs the project's test dependencies, and installs Chromium plus Linux system dependencies. |
| 32–34 | Run smoke tests | Runs pytest from `tricentis_smoke` against `tests/`, in verbose mode, using Chromium. |
| 36–38 | Upload test report | Uses `actions/upload-artifact@v4` to preserve test output after the job. |
| 37 | `if: always()` | Attempts the upload even if an earlier test step failed. |
| 40–43 | Artifact name and paths | Names the downloaded artifact `tricentis-smoke-report`; uploads the timestamped workspace HTML report and `tricentis_smoke/test_run.log`. |
| 44 | `if-no-files-found: warn` | Warns if a listed artifact path is missing without changing a test result to a pass or making the workflow fail for that reason alone. |

### Execution sequence

1. GitHub receives a push, pull request event, or manual dispatch.
2. The workflow checks out the selected commit on a disposable Ubuntu runner.
3. Python 3.12 and pip caching are configured.
4. Project requirements and Playwright Chromium/system dependencies are installed.
5. `python -m pytest tests/ -v --browser chromium` runs. Pytest's exit code determines the test step result.
6. The upload step runs even on test failure and attaches available logs/reports to the run.
7. Review the run summary, failed test traceback, and artifact in **Actions**. A green check means pytest exited successfully; it does not replace SDET review of coverage, assertions, or test data.

## 3. Step-by-step GitHub setup

1. **Keep the workflow in the expected path.** GitHub discovers workflow files under `.github/workflows/`. This repository already has `smoke-tests.yml` there.
2. **Check repository layout.** The workflow assumes the test project is `tricentis_smoke/`, dependencies are in `tricentis_smoke/requirements.txt`, and tests are in `tricentis_smoke/tests/`.
3. **Review triggers.** Current `push:` runs on every branch. If CI should run only on selected branches, add an explicit `branches:` filter; do not accidentally exclude the default branch or pull requests.
4. **Protect the main branch.** In repository settings, require pull requests and require the `smoke-tests` status check before merge. Avoid direct pushes to `main` for routine changes.
5. **Keep permissions least-privilege.** `contents: read` is sufficient for checkout and test execution. Do not grant write permissions unless a separately reviewed CI feature requires them.
6. **Run it manually once.** Open **Actions → Tricentis Smoke Tests → Run workflow**, select a branch, and start the run. `workflow_dispatch` must be present in the default branch's workflow for the manual button to be available.
7. **Validate a pull request.** Push a test or workflow change to a feature branch and open a PR. Confirm the check appears and that failures block merging under the repository's branch protection rules.
8. **Review artifacts and retention.** Download `tricentis-smoke-report` from the workflow run. Set organization-appropriate artifact retention in repository or organization settings if the default is unsuitable.
9. **Review third-party actions.** The current workflow uses version tags (`@v4`, `@v5`). For higher-assurance environments, pin actions to reviewed commit SHAs and maintain them deliberately.

No CI secrets are required by the current smoke tests. Do not add credentials to YAML, test code, command arguments, or logs. If a future test needs a secret, store it in GitHub Actions Secrets or a protected Environment and scope it to the smallest required workflow/job.

## 4. Run locally in different environments

Commands assume the repository has already been cloned and the shell is at its root. The CI runner uses Python 3.12; use the same version locally when reproducing CI failures.

### Ubuntu / Debian Linux (Bash)

If Python 3.12 and venv support are not installed:

```bash
sudo apt-get update
sudo apt-get install -y python3.12 python3.12-venv
```

Run the suite:

```bash
cd tricentis_smoke
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
python -m pytest tests/ -v --browser chromium
```

### macOS (Bash or Zsh)

Install Python 3.12 if needed (for example, with Homebrew), then:

```bash
cd tricentis_smoke
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests/ -v --browser chromium
```

### Windows PowerShell

Use the Python launcher to select Python 3.12. The commands below do not require activating the environment, so they also work when PowerShell script activation is restricted.

```powershell
Set-Location .\tricentis_smoke
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m pytest tests/ -v --browser chromium
```

### Windows Command Prompt (CMD)

```bat
cd /d tricentis_smoke
py -3.12 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests/ -v --browser chromium
```

### Windows Git Bash

```bash
cd tricentis_smoke
py -3.12 -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests/ -v --browser chromium
```

### Focused SDET test commands

Run these from `tricentis_smoke/` after installing dependencies:

```bash
python -m pytest tests/test_header.py -v --browser chromium
python -m pytest tests/test_localization.py -v --browser chromium
python -m pytest tests/ -m smoke -v --browser chromium
```

For CI-parity debugging, use the same Python version, browser, test path, and command as the workflow. Do not remove or weaken assertions to make a local run green.

## 5. SDET CI/CD practices

- **Stable test design:** use user-visible behavior and stable locators; avoid arbitrary sleeps, forced actions, and order-dependent shared state.
- **Meaningful assertions:** assert the product contract, not implementation details. Never change expected behavior merely to obtain a green build.
- **Failure triage:** distinguish product defects, automation defects, environment/collection errors, and flaky tests. Preserve traceback, browser version, test ID, and run URL for investigation.
- **Isolation:** use independent test data and contexts. Avoid running tests against a production system if the test can mutate data or trigger side effects.
- **Signal over retries:** do not add automatic retries or `continue-on-error` just to hide a failure. First establish a reproducible root cause.
- **Least privilege:** tests need read-only repository access. Do not expose write tokens or unrelated secrets to pull-request jobs.
- **Reproducibility:** keep Python/browser versions aligned with CI and update them intentionally. The current workflow caches pip packages, not browser binaries.
- **Review gates:** merge only after required checks pass and a human has reviewed test failures and changes to assertions, fixtures, and workflow permissions.

## 6. Workflow changes and troubleshooting

- **Change the Python version:** edit `python-version` at workflow line 21 and validate the dependency/browser combination on a branch first.
- **Change test selection:** edit the pytest command at line 34. Use only paths and markers that exist; confirm a nonzero collection count.
- **Change browser:** update both the Playwright install command (line 30) and pytest `--browser` option (line 34). Install the matching browser in CI.
- **Change timeout:** edit `timeout-minutes` at line 14 based on measured runtime and setup cost; do not increase it to mask hung tests.
- **Change triggers:** edit lines 3–6 and test both push and PR behavior. Remember `push:` without `branches:` includes all branches.
- **No workflow run:** confirm the file is under `.github/workflows/`, YAML parses, the event matches a configured trigger, and Actions are enabled for the repository.
- **Dependency/browser failure:** inspect the install step and confirm the requirements file and Chromium install command match the runner OS.
- **Test failure:** open the failed pytest step, identify the exact test and traceback, reproduce locally using the same Python/Chromium command, and classify the cause before proposing a patch.
- **Missing report:** check the artifact upload step and file paths. `if: always()` runs after a failure, but cannot upload a file that was never created.
- **Slow or unstable suite:** measure setup and per-test durations; remove shared state and network dependency where possible before increasing timeouts.

## 7. Reports and evidence

The pytest configuration in `tricentis_smoke/conftest.py` writes timestamped HTML reports to the repository-root `reports/` directory. The workflow artifact paths are aligned to that output:

- `reports/report_*.html`
- `tricentis_smoke/test_run.log`

The artifact is named `tricentis-smoke-report`. Download it from the completed Actions run. The report upload is diagnostic evidence; the pytest process exit code remains the test result.
