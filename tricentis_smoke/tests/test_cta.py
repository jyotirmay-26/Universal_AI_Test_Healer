import re
import pytest
from playwright.sync_api import expect
from pages.locator import Locator

pytestmark = pytest.mark.smoke


def test_tc17_contact_us_cta(ta_page):
    # Using locator centralization for Contact us CTA
    contact_locator = Locator.utility_link("Contact us")
    ta_page.page.locator(contact_locator[1]).first.click()
    expect(ta_page.page).to_have_url(re.compile(r"/contact-us"))
    assert "Contact us" in ta_page.page.title()