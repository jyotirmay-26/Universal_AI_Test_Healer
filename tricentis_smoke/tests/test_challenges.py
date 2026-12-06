import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.smoke


def test_tc11_section_heading(ta_page):
    # Using heading method directly - original approach
    expect(ta_page.heading("Top challenges with test automation")).to_be_attached()


def test_tc12_six_challenge_cards(ta_page):
    for name in ta_page.CHALLENGES:
        # Using page-level heading method with challenge names
        expect(ta_page.heading(name)).to_be_attached()