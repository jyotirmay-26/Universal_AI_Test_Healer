from .base_page import BasePage
from pages.locator import Locator


class TestAutomationPage(BasePage):
    __test__ = False  # stop pytest collecting this class
    PATH = "/solutions/test-automation"

    CHALLENGES = [
        "Slow test authoring",
        "Poor environment fit",
        "High test maintenance",
        "Slow troubleshooting",
        "Fast execution",
        "Skills match",
    ]
    PRODUCTS = {
        "Tosca": "/products/automate-continuous-testing-tosca",
        "Testim": "/products/test-automation-web-apps-testim",
        "Testim Salesforce": "/products/test-automation-salesforce",
    }
    FOOTER_LINKS = [
        "Careers",
        "Customer support",
        "Case studies",
        "Demos & Trials",
        "Privacy Policy",
        "Terms and Conditions",
        "Sitemap",
    ]

    def __init__(self, page: BasePage.__init__.__annotations__['page']):
        super().__init__(page)
        self.locator = Locator()

    @property
    def h1(self):
        return self.page.get_by_role("heading", level=1)

    @property
    def header(self):
        return self.page.get_by_role("banner")

    @property
    def articles(self):
        return self.page.locator("article")

    # Hero section properties - using locator centralization
    @property
    def hero_heading(self):
        return self.page.get_by_role("heading", level=2)

    @property
    def learn_more_link(self):
        return self.page.get_by_role("link", name="Learn more")

    # Challenges section properties
    @property
    def challenges_heading(self):
        return self.page.get_by_role("heading", name="Top challenges with test automation")

    # Solutions section properties
    @property
    def solutions_heading(self):
        return self.page.get_by_role("heading", name="Solutions")

    # CTA properties
    @property
    def cta_button(self):
        return self.page.get_by_role("button", name="Get started")

    # Footer properties
    @property
    def footer(self):
        return self.page.get_by_role("contentinfo")

    @property
    def copyright_text(self):
        return self.page.get_by_text("Copyright ©2026 Tricentis")

    # Language selector
    @property
    def language_selector(self):
        return self.page.get_by_role("button", name="Select language")

    # Social media links - using locator utility methods
    @property
    def twitter_link(self):
        return self.locator.utility_link("Twitter")

    @property
    def facebook_link(self):
        return self.locator.utility_link("Facebook")

    @property
    def linkedin_link(self):
        return self.locator.utility_link("Linkedin")

    @property
    def shiftsync_link(self):
        return self.locator.utility_link("Shiftsync")

    @property
    def youtube_link(self):
        return self.locator.utility_link("Youtube")