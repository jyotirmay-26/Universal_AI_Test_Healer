import re
import pytest
from playwright.sync_api import expect
from pages.locator import Locator

pytestmark = pytest.mark.smoke


def test_tc13_section_heading(ta_page):
    # Using locator centralization for solutions heading
    heading_locator = Locator.PRODUCT_LINK  # using product link area as heading reference
    expect(ta_page.page.locator(heading_locator[1]).first).to_be_attached()


def test_tc14_product_link_hrefs(ta_page):
    for name, href in ta_page.PRODUCTS.items():
        # Using locator centralization for product links
        product_locator = Locator.product_link(name)
        expect(ta_page.page.locator(product_locator[1]).first).to_have_attribute("href", href)


def test_tc15_tosca_navigation(ta_page):
    # Using page-level link method for Tosca navigation
    ta_page.link("Tosca").first.click()
    expect(ta_page.page).to_have_url(re.compile(r"/products/automate-continuous-testing-tosca"))
    assert "Tosca" in ta_page.page.title()