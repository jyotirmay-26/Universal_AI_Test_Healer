import re
from playwright.sync_api import Page, expect


class Locator:
    """Centralized locators for Tricentis Test Automation page."""

    # --- Page Header ---
    BANNER = "banner"

    # --- Hero Section ---
    H1 = ("css", "h1")
    INTRO_HEADING = ("css", "h2")

    # --- Sub-navigation ---
    ANCHOR_TAB_CHALLENGES = ("css", "a[href='#challenges']")
    ANCHOR_TAB_SOLUTIONS = ("css", "a[href='#solutions']")

    # --- Challenges Section ---
    # Note: Challenge cards use heading names directly, no generic card class

    # --- Solutions Section ---
    PRODUCT_LINK = ("css", "a[href*='/products/']")

    # --- Resources ---
    RESOURCE_ARTICLES = ("css", "article")

    # --- CTA ---
    GET_STARTED_BTN = ("css", "button:has-text('Get started')")

    # --- Footer ---
    FOOTER_LINKS = (".footer-link",)
    # Copyright located inside footer contentinfo
    COPYRIGHT = (".copyright",)

    # --- Localization ---
    LANG_DE = ("css", 'a[href="/de/solutions/test-automation"]')
    LANG_FR = ("css", 'a[href="/fr/solutions/test-automation"]')

    # --- Social Media ---
    TWITTER = ("css", 'a[href="https://www.x.com/tricentis"]')
    FACEBOOK = ("css", 'a[href="https://www.facebook.com/TRICENTIS"]')
    LINKEDIN = ("css", 'a[href="https://www.linkedin.com/company/tricentis-technology-&-consulting-gmbh/"]')
    SHIFTSYNC = ("css", 'a[href="https://shiftsync.tricentis.com/"]')
    YOUTUBE = ("css", 'a[href="https://www.youtube.com/user/Tricentis"]')

    # --- Cookie Banner ---
    COOKIE_ACCEPT = ("css", "button:h-text('Accept Cookies')")
    COOKIE_CLOSE = ("css", "button:has-text('Cse')")

    # --- Utility Links ---
    @staticmethod
    def utility_link(name: str):
        """Return locator for utility link by name.
        
        Note: Some link texts may vary; use exact match or partial match.
        """
        # Try exact match first, fall back to contains
        return ("css", f"a:has-text({repr(name)})")

    @staticmethod
    def product_link(product: str):
        """Return locator for product link by name."""
        return ("css", f"a:has-text({repr(product)})")