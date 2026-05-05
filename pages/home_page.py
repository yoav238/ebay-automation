"""
pages/home_page.py

Page Object for the eBay home page (https://www.ebay.com).

Responsibilities:
- Open the home page
- Type a query into the search box and submit

Does NOT know about prices, filters, or cart - those belong to other layers.
"""

from playwright.sync_api import Page

from pages.base_page import BasePage


class HomePage(BasePage):
    """Models the eBay home page - search box and submit only."""

    # ---------- Locators ----------
    # Stored as strings/builders so they're lazily evaluated.
    # Multiple strategies for robustness against minor markup changes.

    SEARCH_INPUT_ID = "#gh-ac"                          # primary: stable id
    SEARCH_INPUT_PLACEHOLDER = "Search for anything"    # fallback: by placeholder
    SEARCH_BUTTON_ID = "#gh-search-btn"                 # search submit button
    SEARCH_BUTTON_XPATH = "//input[@type='submit' and @value='Search'] | //button[@id='gh-search-btn']"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # ---------- Actions ----------

    def open(self) -> "HomePage":
        """Navigate to the eBay home page."""
        self.log.info("Opening eBay home page")
        self.navigate("")
        self.wait_for_load()
        return self

    def search(self, query: str) -> None:
        """Type the query into the search box and submit."""
        self.log.info(f"Searching for: {query!r}")

        search_box = self._search_input()
        search_box.click()
        search_box.fill(query)

        # Submit via Enter (more reliable than clicking the button across themes)
        search_box.press("Enter")

        self.wait_for_load()

    # ---------- Locator helpers ----------

    def _search_input(self):
        """Return a locator for the search input, falling back gracefully."""
        # Primary: by id
        primary = self.page.locator(self.SEARCH_INPUT_ID)
        if primary.count() > 0:
            return primary.first
        # Fallback: by placeholder
        return self.page.get_by_placeholder(self.SEARCH_INPUT_PLACEHOLDER)

    def _search_button(self):
        """Return a locator for the search button (XPath-based, per exercise spec)."""
        return self.page.locator(f"xpath={self.SEARCH_BUTTON_XPATH}").first
