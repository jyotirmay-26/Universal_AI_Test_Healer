import re
import pytest
from playwright.sync_api import expect
from pages.locator import Locator

pytestmark = pytest.mark.smoke


def test_tc09_anchor_tabs_present(ta_page):
    for anchor in ("#challenges", "#solutions"):
        # Using locator centralization for anchor tabs
        anchor_locator = Locator.ANCHOR_TAB_CHALLENGES if anchor == "#challenges" else Locator.ANCHOR_TAB_SOLUTIONS
        expect(ta_page.page.locator(anchor_locator[1]).first).to_be_attached()


def test_tc10_solutions_anchor_updates_hash(ta_page):
    # Using locator centralization for solutions anchor
    solutions_locator = Locator.ANCHOR_TAB_SOLUTIONS
    ta_page.page.locator(solutions_locator[1]).first.click(force=True)
    expect(ta_page.page).to_have_url(re.compile(r"#solutions$"))