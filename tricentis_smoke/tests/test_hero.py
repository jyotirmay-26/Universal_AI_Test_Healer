import pytest
from playwright.sync_api import expect
from pages.locator import Locator

pytestmark = pytest.mark.smoke


def test_tc07_h1(ta_page):
    # Using locator centralization for H1
    h1_locator = Locator.H1
    expect(ta_page.page.locator(h1_locator[1]).first).to_have_count(1)
    expect(ta_page.page.locator(h1_locator[1]).first).to_contain_text("Test Automation")


def test_tc08_intro_heading(ta_page):
    # Using locator centralization for heading
    heading_locator = Locator.INTRO_HEADING
    expect(ta_page.page.locator(heading_locator[1]).first).to_be_visible()
