# Playwright Python playbook

Detect whether the repository uses playwright.sync_api or playwright.async_api. Preserve it; never mix sync and async or convert the framework.

- Inspect traceback, available trace, screenshot, DOM, browser console and relevant route/state. Do not alter the project just to enable tracing without approval.
- Strict mode violation: determine which element matches the intended action; scope a unique locator rather than choosing first/nth without evidence.
- Timeout: distinguish absent element, wrong page/frame, navigation, visibility, disabled state or obstruction. A timeout alone does not justify healing.
- Prefer stable get_by_test_id, get_by_role with accessible name, get_by_label or scoped locators consistent with the application contract.
- For iframes use the intended frame scope; for open shadow DOM respect Playwright locator support. Do not bypass closed shadow roots or use XPath to pierce them.
- Rely on Playwright actionability and web-first assertions. Do not use force, arbitrary waits or weaken expect conditions to make a test pass.
- Keep page object and fixture boundaries, browser context and storage state unchanged unless the root cause is proven and the exact change is approved.
## Sync versus async
- Sync projects: keep synchronous fixture setup, browser/page lifecycle and locator calls; do not add await or async event loops.
- Async projects: preserve async fixtures and event-loop ownership, await browser/locator operations and assertions where required, and use the project's existing async runner/plugin. Do not call the sync API inside the async flow or change dependency settings to conceal fixture errors.
- Both: keep the same user-visible target, strict locator matching, frame scope, wait semantics and intended business assertion.

- Verify identity, uniqueness and the same intended action before proposing the change. Rerun the affected test and related tests when safe.
