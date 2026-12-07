import base64
from datetime import datetime, timedelta, timezone
import pytest
import pytest_html
import logging
import re
import sys
from pathlib import Path
from playwright.sync_api import Error as PlaywrightError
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


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Write timestamped HTML reports to the workspace reports directory."""
    if hasattr(config, "workerinput"):
        return

    reports_dir = Path(__file__).resolve().parent.parent / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    ist = timezone(timedelta(hours=5, minutes=30))

    expected_name = re.compile(r"report_\d{2}_\d{2}_\d{2}_\d{2}_\d{2}(?:_\d+)?\.html")
    for existing_report in reports_dir.glob("report*.html"):
        if expected_name.fullmatch(existing_report.name):
            continue
        modified = datetime.fromtimestamp(existing_report.stat().st_mtime, ist)
        timestamp = modified.strftime("%H_%M_%d_%m_%y")
        renamed_report = reports_dir / f"report_{timestamp}.html"
        suffix = 2
        while renamed_report.exists():
            renamed_report = reports_dir / f"report_{timestamp}_{suffix}.html"
            suffix += 1
        existing_report.rename(renamed_report)

    previous_reports = sorted(
        reports_dir.glob("report_*.html"),
        key=lambda report: report.stat().st_mtime,
        reverse=True,
    )
    for old_report in previous_reports[2:]:
        old_report.unlink()

    timestamp = datetime.now(ist).strftime("%H_%M_%d_%m_%y")
    report_path = reports_dir / f"report_{timestamp}.html"
    suffix = 2
    while report_path.exists():
        report_path = reports_dir / f"report_{timestamp}_{suffix}.html"
        suffix += 1
    config.option.htmlpath = str(report_path)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    report_extras = list(getattr(report, "extras", []))

    captured_sections = [
        f"{name}:\n{content}"
        for name, content in report.sections
        if "log" in name.lower() or "stdout" in name.lower() or "stderr" in name.lower()
    ]
    if captured_sections:
        report_extras.append(
            pytest_html.extras.text(
                "\n\n".join(captured_sections),
                name=f"Captured logs ({report.when})",
            )
        )

    if report.failed and getattr(report, "longreprtext", None):
        report_extras.append(
            pytest_html.extras.text(report.longreprtext, name="Assertion details")
        )

    if report.when == "call":
        page = item.funcargs.get("page")
        if page is not None:
            try:
                screenshot = page.screenshot(full_page=True)
            except PlaywrightError as error:
                report_extras.append(
                    pytest_html.extras.text(
                        f"Screenshot capture failed: {error}",
                        name="Screenshot error",
                    )
                )
            else:
                label = "Failure screenshot" if report.failed else "Final screenshot"
                encoded_screenshot = base64.b64encode(screenshot).decode("ascii")
                report_extras.append(
                    pytest_html.extras.image(
                        encoded_screenshot,
                        name=label,
                        mime_type="image/png",
                    )
                )

    report.extras = report_extras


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