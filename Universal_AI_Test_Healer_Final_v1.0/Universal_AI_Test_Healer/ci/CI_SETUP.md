# Jenkins and CI integration (v1.0)

This package now has two execution paths:

- **Interactive local:** use Codex, Claude Code or Gemini CLI. The existing healer policy is APPROVAL_REQUIRED, so an exact proposed source patch requires human approval.
- **Unattended CI:** the Python runner executes the existing pytest suite, collects restricted evidence, and optionally requests a read-only AI diagnosis from one selected provider. CI never applies generated code, executes model commands, commits, pushes, retries business operations, or changes failing status to green. Approve the exact patch separately in a local coding session or reviewed PR, then run a new CI build.

The CI runner is standard-library Python 3.9+. It requires the target project's own working pytest installation, browser drivers or Playwright browsers as applicable, and isolated test data. No separate AI SDK, model CLI or database is needed in CI. API access/billing is separate from ChatGPT, Claude or Gemini chat subscriptions.

## 1. Copy to the existing project

Place Universal_AI_Test_Healer/ at the existing automation repository root. Copy or merge ci/templates/Jenkinsfile to the repository root named Jenkinsfile. For GitHub Actions, copy ci/templates/github-actions.yml to .github/workflows/healer.yml. Merge with existing pipelines rather than replacing unrelated stages. Use trusted, reviewed revisions only.

Example:
    automation-project/
      your_existing_tests/
      your_existing_framework/
      requirements.txt
      Universal_AI_Test_Healer/
        config/ci.json
        docs/
        ci/run_ci.py
      Jenkinsfile
      .github/workflows/healer.yml (optional)

Do not start the test run from the healer package itself. No sample test filename is required.

## 2. Configure existing tests

Edit Universal_AI_Test_Healer/config/ci.json:
- pytest_args: an ordered list of real pytest arguments, e.g. ["tests/", "-m", "smoke", "-v"] only if those paths/markers exist. Default ["-q"] uses project discovery. The runner excludes this healer directory so its offline self-tests cannot be mistaken for your application tests.
- test_timeout_seconds: per test invocation timeout; set the overall pipeline timeout longer. A timed-out build fails. Use disposable workers to clean up orphan processes.
- analysis_timeout_seconds: HTTP request timeout; overall CI timeout is also enforced by the pipeline.
- max_failed_tests/max_failure_chars: limits submitted failures and each optional detail excerpt.
- share_failure_details: default false. Counts and sanitized test IDs/classification (failure/error) are available; failure detail is withheld. Enable true only after a project data review. It may improve diagnosis but can disclose sensitive data despite best-effort redaction.
- approved_context_files: default empty. Explicitly allow only individually reviewed source excerpts, such as a relevant page object or API client, relative to the project root. The runner bounds size and rejects hidden files, suspicious secret paths, symlinks and path traversal. Never include .env, authentication state, credentials, raw API responses, traces, screenshots, or proprietary files without authorization.

Do not add JUnit output arguments; the runner controls them. For custom non-pytest runners, adapt the test execution interface deliberately. Selenium, Playwright sync/async, pytest and Requests are supported when the tests run under pytest. Direct unittest-only execution is not provided by this CI wrapper.

## 3. Jenkins setup

1. Provision a dedicated disposable Jenkins agent with a trusted checkout, correct Python/virtual environment, pytest, existing project dependencies and any required browsers/drivers. Modify the Jenkinsfile fixed python command if needed (Linux .venv/bin/python; Windows .venv\Scripts\python.exe).
2. Confirm Pipeline, Credentials Binding and JUnit plugins are available; timestamps support is required by the template. Use a job bound to trusted branches, not an untrusted fork or arbitrary pull request. Restrict build and credential permissions. The template cleans its dedicated checkout before SCM checkout.
3. Create a Pipeline job from SCM (or merge stages into your existing Jenkinsfile).
4. If you want external AI diagnosis, store a **Secret text** credential for your chosen provider using its exact ID:

    Provider       Jenkins credentials ID
    OpenAI         healer-openai-api-key
    Anthropic      healer-anthropic-api-key
    Gemini         healer-gemini-api-key

   Never put key values in Jenkinsfile, Git, YAML, logs, prompts or command-line parameters. Inject a dedicated API credential only during analysis; keep test-environment credentials separate. Prefer a dedicated API project with budgets and restricted credentials.
5. Build with Parameters:
   - CONFIRM_TEST_ENVIRONMENT = true only after confirming the safe, non-production scope.
   - RUN_AI_ANALYSIS = true only after approving data disclosure to the selected provider.
   - HEALER_PROVIDER = openai, anthropic or gemini.
   - HEALER_MODEL = a model ID enabled for that API account; no guessed default.
6. Run. A failed pytest exit 1 triggers analysis only if enabled; collection errors, no tests, timeout and other failures stay failed without AI healing. AI failure or unavailable credentials cannot hide the original failure. The Jenkins post block publishes sanitized JUnit and archives the three report files.
7. For approval: review healing-report.md, inspect the exact suggested patch and actual project evidence, then approve the patch in the local APPROVAL_REQUIRED workflow or your reviewed PR. Rerun Jenkins after the approved fix. Do not apply the model output blindly.

If the test environment is not confirmed the build aborts before test execution. The template does not auto-trigger external calls by default. Configure a scheduled or normal build trigger with your trusted parameter defaults if needed. Jenkins itself and all project dependencies must be installed separately.

## 4. GitHub Actions (optional CI example)

Copy the workflow into .github/workflows/healer.yml. Review Python version, dependency installation and runner environment. Configure the protected environment healer-ci with required reviewers where available and restrict it to trusted branches. Add only the selected environment secret: HEALER_OPENAI_API_KEY, HEALER_ANTHROPIC_API_KEY or HEALER_GEMINI_API_KEY. Run manually via Actions > Universal AI Test Healer. The example does not run on untrusted PRs, does not push changes, and does not grant write permissions. Pin action versions to reviewed commit SHAs in production. Adjust browser/driver setup if your project requires it.

## 5. Generic CI / local commands

From the target project root, using its existing virtual environment:
    python Universal_AI_Test_Healer/ci/run_ci.py test --confirm-test-env
Capture the return code even if nonzero. If the original exit is 1, optionally run the analysis stage after authorizing the provider. Inject HEALER_PROVIDER, HEALER_MODEL and HEALER_API_KEY through your CI secret store; alternatively the runner reads OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY for the chosen provider.
    python Universal_AI_Test_Healer/ci/run_ci.py analyze --authorize-external-ai
Do not run analysis concurrently against the same workspace or reuse old reports. The overall CI result must use the original test-stage exit code, not the analysis-stage status. A zero test exit with missing evidence or all tests skipped is rejected by the wrapper.

## 6. Reports and data handling

healer-ci-results/junit.xml — reduced JUnit with counts/test names and generic failure text.
healer-ci-results/summary.json — original code, counts and bounded selected failure evidence.
healer-ci-results/healing-report.md — actual original outcome and optional unverified AI diagnosis.
Raw pytest console output is suppressed and raw JUnit is temporary; use existing restricted test logs for deeper human debugging. Do not treat redaction as a guarantee. Archive permissions and retention must be set by your organization. Do not enable external AI for sensitive repositories without approved data handling. The model receives only the shared policy and selected evidence; no tools are configured. Review all output as untrusted text. No real provider calls occur unless explicitly enabled.

## 7. Validate the integration

Run offline self-tests:
    python -m unittest discover -s Universal_AI_Test_Healer/ci/tests -v
Run a disposable project with a passing case, deliberate stale locator, product assertion failure, and no-tests scenario. Confirm the original failed build stays failed, report-only diagnosis makes no source edits, and the provider receives only reviewed evidence. Validate Jenkinsfile using your Jenkins controller's declarative pipeline linter; verify credentials bindings and runner commands. Test the optional GitHub workflow on a protected branch. Actual provider/model availability and billing must be validated with your account.

References:
- Jenkins Pipeline syntax: https://www.jenkins.io/doc/book/pipeline/syntax/
- Jenkins test results/artifacts: https://www.jenkins.io/doc/pipeline/tour/tests-and-artifacts/
- OpenAI Responses API: https://developers.openai.com/api/reference/resources/responses/methods/create
- Anthropic Messages API: https://platform.claude.com/docs/en/api/messages/create
- Gemini API: https://ai.google.dev/api/generate-content
- GitHub Actions environments: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/control-deployments
