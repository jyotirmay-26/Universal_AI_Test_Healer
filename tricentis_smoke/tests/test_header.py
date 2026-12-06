import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.smoke


def test_tc04_header_visible(ta_page):
    expect(ta_page.header).to_be_visible()


@pytest.mark.parametrize("name", ["Support", "Contact", "Get started"])
def test_tc05_utility_links(ta_page, name):
    # Using page-level link method - proven working approach
    expect(ta_page.link(name).first).to_be_attached()


def test_tc06_announcement_banner_link(ta_page):
    # Using page-level link method
    expect(ta_page.link("Learn more").first).to_have_attribute("href", "/one")