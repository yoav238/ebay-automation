"""
pages/search_results_page.py

Page Object for the eBay search results page.

Responsibilities:
- Apply min/max price filter (if available)
- Extract item URLs that match a price condition (uses XPath, per spec)
- Navigate pagination (Next button)
- Read item prices from result cards

Does NOT decide WHICH items to take or HOW MANY - that's the service's job.
"""

from typing import List, Optional

from playwright.sync_api import Page, Locator

from pages.base_page import BasePage
from utils.price_parser import parse_price


class SearchResultsPage(BasePage):
    """eBay search results page - filtering, extraction, paging."""

    # ---------- Locators ----------
    # XPath for item cards (per exercise spec: "שלוף בעזרת xpath")
    # Each result card on eBay typically has class 's-item' or 's-card'
    ITEM_CARD_XPATH = "//li[contains(@class,'s-card s-card') and @data-gr4]"
    #ITEM_LINK_XPATH = "//li[contains(@class,'s-card s-card--vertical') and @data-gr4]//a[@class ='s-card__link image-treatment']"
    ITEM_LINK_XPATH = ".//a[@class ='s-card__link image-treatment']"
    ITEM_PRICE_XPATH = ".//span[contains(@class,'price')]"
    CART_BUTTON_XPATH = ""

    # Price filter inputs (sidebar)
    MIN_PRICE_INPUT = "input[aria-label*='Minimum'], input[placeholder*='Min']"
    MAX_PRICE_INPUT = "input[aria-label*='Maximum'], input[placeholder*='Max']"
    PRICE_SUBMIT_BUTTON = "button[aria-label*='Submit price']"

    # Pagination
    NEXT_BUTTON = "a.pagination__next, a[aria-label='Go to next search page']"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # ---------- Filter ----------

    def apply_max_price_filter(self, max_price: float) -> bool:
        """
        Apply a maximum price filter via the sidebar inputs.
        Returns True if filter was successfully applied, False if not available.
        """

        max_input = self.page.locator(self.MAX_PRICE_INPUT).first
        try:
            max_input.wait_for(state="visible", timeout=5000)
        except Exception:
            self.log.warning("Max price filter not found within 5s - skipping UI filter")
            return False

        try:
            self.log.info(f"Applying max price filter: {max_price}")
            max_input.fill(str(int(max_price)))
            max_input.press("Enter")
            self.wait_for_load()
            return True
        except Exception as e:
            self.log.warning(f"Could not apply price filter via UI: {e}")
            return False

    # ---------- Extraction ----------

    def get_items_under_price(self, max_price: float) -> List[dict]:
        """
        Return a list of {'url': str, 'price': float} for items on the
        current page whose price is <= max_price.

        Uses XPath as required by the exercise.
        Skips items with unparseable prices (sponsored cards, ranges, etc).
        """
        cards = self.page.locator(f"xpath={self.ITEM_CARD_XPATH}")

        # Wait for results to render - eBay loads cards via JS after DOM is ready
        try:
            cards.first.wait_for(state="visible", timeout=10000)
        except Exception:
            self.log.warning("No item cards appeared within 10s timeout")

        count = cards.count()
        self.log.info(f"Found {count} item cards on this page")

        results = []
        for i in range(count):
            card = cards.nth(i)
            url = self._extract_url(card)
            price = self._extract_price(card)

            if url is None or price is None:
                continue
            if price > max_price:
                continue
            # Filter out duplicates (eBay sometimes repeats sponsored items)
            if any(r["url"] == url for r in results):
                continue

            results.append({"url": url, "price": price})

        self.log.info(f"{len(results)} items matched price <= {max_price}")
        return results

    def _extract_url(self, card: Locator) -> Optional[str]:
        """Extract the product URL from an item card."""
        link = card.locator(f"xpath={self.ITEM_LINK_XPATH}").first
        if link.count() == 0:
            return None
        href = link.get_attribute("href")
        if not href or "ebay.com" not in href:
            return None
        # Strip eBay tracking parameters for cleaner URLs
        return href.split("?")[0] if "?" in href else href

    def _extract_price(self, card: Locator) -> Optional[float]:
        """Extract and parse the price from an item card."""
        price_el = card.locator(f"xpath={self.ITEM_PRICE_XPATH}").first
        if price_el.count() == 0:
            return None
        try:
            text = price_el.inner_text(timeout=2000).strip()
            return parse_price(text)
        except (ValueError, Exception) as e:
            self.log.debug(f"Skipping unparseable price: {e}")
            return None

    # ---------- Pagination ----------

    def has_next_page(self) -> bool:
        """Check whether a Next pagination button exists and is enabled."""
        next_btn = self.page.locator(self.NEXT_BUTTON).first
        if next_btn.count() == 0:
            return False
        # Disabled "Next" usually has aria-disabled='true' or class 'disabled'
        aria_disabled = next_btn.get_attribute("aria-disabled")
        if aria_disabled == "true":
            return False
        return next_btn.is_visible()

    def go_to_next_page(self) -> None:
        """Click Next and wait for the new page to load."""
        self.log.info("Navigating to next results page")
        self.page.locator(self.NEXT_BUTTON).first.click()
        self.wait_for_load()
