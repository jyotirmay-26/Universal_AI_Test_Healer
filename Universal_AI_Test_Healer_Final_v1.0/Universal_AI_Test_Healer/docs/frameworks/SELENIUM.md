# Selenium Python playbook

Inspect imports, driver initialization, page objects, waits and the failed interaction. Check screenshots, page source and browser logs provided by the test framework without exposing secrets.

- NoSuchElement: check expected page state, frame/window, selector freshness and intended semantic identity. If the element truly disappeared, report a possible product defect.
- StaleElementReference: establish DOM replacement; prefer locating the intended element again at the correct step instead of reusing an obsolete handle.
- Timeout: inspect the awaited condition and actual UI state; use explicit waits for the intended condition only when evidence supports a test synchronization defect.
- ElementClickIntercepted: inspect overlay, loading state or accessibility. Do not force a JavaScript click or hide an actual obstruction.
- Ambiguous locators: establish identity and uniqueness; prefer stable test IDs/attributes and scoped selectors. Do not choose an arbitrary first match.
- Preserve WebDriver fixtures, teardown, waits and page-object ownership. Avoid broad exception suppression, blanket retries and fixed sleeps.
- Verify the same test plus tests that reuse the changed locator/helper, with actual outcomes.
