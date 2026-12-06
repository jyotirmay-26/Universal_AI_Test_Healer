import pytest
import logging
import sys
from pathlib import Path
from pages.test_automation_page import TestAutomationPage

# Configure logging - always write to test_run.log in current directory
LOG_FILE = "test_run.log"

handlers = [logging.StreamHandler(sys.stdout)]

try:
    Path(LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
    handlers.append(logging.FileHandler(LOG_FILE))
except Exception:
    pass

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=handlers
)

logger = logging.getLogger('Universal_AI_Test_Healer')


def pytest_configure(config):
    """Configure pytest with HTML report and tracing."""
    config.option.htmlreport = "report.html"


@pytest.fixture
def ta_page(page):
    """Open the Test Automation page with the cookie banner dismissed."""
    logger.info('Starting test session: Universal_AI_Test_Healer')
    tp = TestAutomationPage(page)
    tp.open()
    logger.info('Page opened successfully: %s', tp.page.url)
    return tp


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Set browser viewport size for the test session."""
    logger.info('Browser context configured: width=%s, height=%s',
                browser_context_args.get('width', 1280),
                browser_context_args.get('height', 800))
    return {**browser_context_args, "viewport": {"width": 1280, "height": 800}}