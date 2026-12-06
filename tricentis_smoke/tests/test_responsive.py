import pytest
from playwright.sync_api import expect
from pages.locator import Locator

pytestmark = pytest.mark.smoke


def test_tc20_mobile_no_horizontal_overflow(ta_page):
    page = ta_page.page
    # Set mobile viewport
    page.set_viewport_size({"width": 375, "height": 812})
    page.reload(wait_until="domcontentloaded")
    # Using locator centralization for H1
    h1_locator = Locator.H1
    expect(page.locator(h1_locator[1]).first).to_be_visible()
    # Calculate horizontal overflow
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    assert overflow <= 5