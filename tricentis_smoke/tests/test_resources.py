import pytest
from playwright.sync_api import expect
from pages.locator import Locator

pytestmark = pytest.mark.smoke


def test_tc16_resource_cards(ta_page):
    # Using locator centralization for resources heading
    expect(ta_page.page.locator(Locator.RESOURCE_ARTICLES[1]).first).to_be_attached()
    assert ta_page.articles.count() >= 2
    assert ta_page.page.locator("article a[href*='/resources/']").count() > 0