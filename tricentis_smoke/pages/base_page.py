from playwright.sync_api import Page
from pages.locator import Locator


class BasePage:
    PATH = "/"

    def __init__(self, page: Page):
        self.page = page
        self.locator = Locator()

    def open(self):
        """Open the page and start trace."""
        # Start Playwright trace for screenshot evidence
        self.page.context.tracing.start(
            screenshots=True,
            snapshots=True,
            sources=True
        )
        response = self.page.goto(self.PATH, wait_until="domcontentloaded")
        self.dismiss_cookie_banner()
        return response

    def end_trace(self):
        """End trace and save report."""
        self.page.context.tracing.stop(path="trace.zip")

    def dismiss_cookie_banner(self):
        try:
            self.page.get_by_role("alertdialog", name="Privacy") \
                .get_by_role("button", name="Close").click(timeout=3000)
        except Exception:
            pass  # banner not shown

    def link(self, name: str, exact: bool = True):
        return self.page.get_by_role("link", name=name, exact=exact)

    def heading(self, name: str, level: int | None = None):
        kwargs = {"name": name}
        if level:
            kwargs["level"] = level
        return self.page.get_by_role("heading", **kwargs)
