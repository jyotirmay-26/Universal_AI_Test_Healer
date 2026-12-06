import time
import pytest
from pages.test_automation_page import TestAutomationPage

pytestmark = pytest.mark.smoke


def test_tc01_http_200_and_url(page):
    """HTTP 200 status + URL check."""
    resp = TestAutomationPage(page).open()
    assert resp.status == 200
    assert "/solutions/test-automation" in page.url


def test_tc02_title(ta_page):
    """Title verification."""
    assert "Test Automation" in ta_page.page.title()


def test_tc03_loads_under_10s(page):
    """Load performance check."""
    start = time.time()
    TestAutomationPage(page).open()
    elapsed = time.time() - start
    assert elapsed < 10