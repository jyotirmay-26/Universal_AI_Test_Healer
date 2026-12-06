import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.smoke


def test_tc18_footer_links_and_copyright(ta_page):
    # Using page-level link method - proven working approach
    for name in ta_page.FOOTER_LINKS:
        expect(ta_page.link(name).first).to_be_attached()
    # Using page-level text method for copyright
    expect(ta_page.page.get_by_text("Copyright ©2026 Tricentis")).to_be_attached()