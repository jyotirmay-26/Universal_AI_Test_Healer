import pytest
from playwright.sync_api import expect
from pages.locator import Locator

pytestmark = pytest.mark.smoke


def test_tc19_german_and_french_links(ta_page):
    page = ta_page.page
    # Using locator centralization for German language link
    de_locator = Locator.LANG_DE
    expect(page.locator(de_locator[1]).first).to_be_attached()
    # Using locator centralization for French language link
    fr_locator = Locator.LANG_FR
    expect(page.locator(fr_locator[1]).first).to_be_attached()
    # Navigate to German localized page
    resp = page.goto("/de/solutions/test-automation", wait_until="domcontentloaded")
    assert resp.status == 200
    # Verify German language tag
    assert page.evaluate("document.documentElement.lang") == "de"