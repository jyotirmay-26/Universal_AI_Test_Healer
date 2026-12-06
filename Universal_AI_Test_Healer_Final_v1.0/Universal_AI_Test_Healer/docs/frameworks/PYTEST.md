# Pytest and Python test framework playbook

Review pytest.ini, pyproject.toml, setup.cfg, conftest.py, fixture scopes, markers, parametrization and existing runner instructions. If unittest is detected instead, follow its existing test discovery and fixtures.

- Collection error: identify import/package/environment issue before changing code.
- Fixture error: inspect scope, dependencies, setup/teardown and isolation; do not bypass prerequisites.
- Test-data setup issue: prove the documented precondition was violated; preserve assertions, coverage and parametrization.
- Intermittent failure: check order dependence, shared state, time and random data, and parallel execution when actually configured. Use bounded diagnostic runs only in safe environments.
- Preserve existing project configuration and markers. Never add skip/xfail, rerun plugins or warning suppression to turn a failure green.
- Select the smallest relevant test node first and related tests after any approved patch. Do not start the entire suite before confirming safety and scope.
- Report collection errors, failures, passes and skips separately. No tests collected is not a pass.
