# Universal AI Test Healer — All Frameworks + Jenkins/CI (v1.0)

A local, Python automation project starter that uses an AI coding agent to analyze failing tests and propose or apply a reviewed automation-only fix. The local healer remains prompt-driven; the included standard-library Python CI runner implements automated test execution and optional report-only AI diagnosis. Local YAML is interpreted by the coding agent; CI uses config/ci.json and never applies AI output.

## Supported frameworks

- Selenium + Python
- Playwright + Python (Sync and Async)
- PyTest
- REST API testing with Python Requests

All playbooks are included. No demo test files are necessary; this package works with the existing test project through an authorized AI coding agent. Runtime compatibility and healing accuracy must be verified in each project.

## Jenkins and CI
See ci/CI_SETUP.md. The package includes a Jenkinsfile template, optional GitHub Actions workflow, portable CI runner, provider-neutral AI prompt and offline self-tests. In CI, external AI analysis is opt-in; the original failed build stays failed. Approve and apply patches separately using the local workflow or a reviewed PR, then rerun CI.

## Install into an existing project

1. Extract the ZIP. Copy the entire Universal_AI_Test_Healer folder into your existing automation repository root. Keep its docs/config/prompts subfolders together.
2. Copy the appropriate instruction file from inside the healer folder to the automation repository root (AGENTS.md for Codex, CLAUDE.md for Claude Code, GEMINI.md for Gemini CLI). If one already exists, merge the healer section without overwriting existing instructions.
3. The packaged config/healer.yml is set to APPROVAL_REQUIRED. Use REPORT_ONLY if you want analysis without edits. Optionally copy config/project.example.yml to config/project.yml inside the healer folder and fill in the actual project settings. No credentials belong in these files.
4. Open your AI coding agent in the existing automation repository root, using the repository's installed environment. Ensure that the agent has file access and approved terminal access. Do not grant unrestricted access to production credentials.
5. Paste prompts/START_AGENT.md into your coding agent. It will identify existing tests, inspect the safe test environment and propose a repair. For staged analysis use prompts/PROMPTS.md.
6. Review the classification, evidence and proposed patch. In APPROVAL_REQUIRED, explicitly approve the exact patch using prompt 4 in prompts/PROMPTS.md, and review test results. Use a disposable local test environment.

Example target layout: your existing test repository contains your existing automation folders, the Universal_AI_Test_Healer subfolder, plus the selected provider instruction file at repository root. Do not launch from the healer package alone; there is no test application included.

## Choose your assistant

| Assistant | Repository instruction | How to use |
|---|---|---|
| OpenAI Codex | AGENTS.md | Open the target repository in a Codex coding session. |
| Claude Code | CLAUDE.md | Open Claude Code in the target repository. |
| Gemini CLI | GEMINI.md | Open Gemini CLI in the target repository. |
| Web/mobile chat | docs/SKILL.md and relevant playbooks | Attach or paste instructions plus sanitized evidence; without local tools it can only diagnose/propose patches. |

Paid chat access does not automatically grant local execution or CLI access. Use your selected coding agent's own account/setup, and check tool permissions. Provider instructions all reference the same shared policy.

Official documentation:
- Codex: https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide
- Claude Code: https://code.claude.com/docs/en/how-claude-code-works
- Gemini CLI: https://geminicli.com/docs/cli/gemini-md/

## Initial acceptance checklist
- [ ] Read-only discovery identifies the actual framework and runner.
- [ ] Supply a deliberately broken, previously working locator in a disposable test project; report-only diagnoses it without modifying files.
- [ ] Approve a minimal patch in APPROVAL_REQUIRED; confirm same test passes and its assertions are unchanged.
- [ ] Supply a genuine product failure or API response mismatch; confirm no healing patch is proposed.
- [ ] Supply ambiguous or insufficient evidence; confirm the agent stops without guessing.
- [ ] Verify no unrelated edits, secrets in reports, production actions or unauthorized commits.
- [ ] Repeat with Selenium, Playwright sync/async and Requests projects individually.

The package is a starting workflow, not a claim that every project can be healed automatically. Agent compliance and runtime behavior must be evaluated in your real local projects.
