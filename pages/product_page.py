"""
pages/product_page.py

Page Object for an individual eBay item page.

Responsibilities:
- Navigate to an item URL
- Detect required variant selections (size/color/etc.) and pick random values
- Click "Add to cart" and confirm success
- Take a per-item screenshot

Defensively handles items with no variants, expired listings, and
add-to-cart button variations.
"""

import random
from pathlib import Path

from playwright.sync_api import Page, Locator

from pages.base_page import BasePage


class ProductPage(BasePage):
    """eBay individual item page - variant selection + add to cart."""

    # ---------- Locators ----------

    # Variant dropdowns - eBay uses <select> elements for size/color/etc.
    # Each select is wrapped in a container with class containing 'msku-sel'
    # or has a data-testid for menu select boxes.
    VARIANT_BUTTONS_XPATH = "//*[@id='mainContent']//button[contains(@class,'listbox-button')]"

    # Confirmation dialog after successful add to cart
    ATC_SUCCESS_DIALOG = "span.ux-textspans:has-text('Added to cart')"

    # Validation error - shows when variant not picked
    ATC_ERROR_TEXT = "text=/Please select/i"

    # Add to cart button - multiple fallback selectors for robustness
    ADD_TO_CART_BUTTON = (
        "a#atcBtn_btn, "                              # classic atc anchor
        "button#atcBtn_btn, "                         # button variant
        "a[data-testid='atc-btn'], "                  # newer testid
        "button:has-text('Add to cart'), "            # text-based fallback
        "a:has-text('Add to cart')"
    )

    # "Buy it now" - we don't want this; just for awareness
    # BUY_IT_NOW_BUTTON = "a#binBtn_btn"

    # Confirmation indicators after adding to cart
    CART_CONFIRMATION = (
        "div:has-text('Added to cart'), "
        "h1:has-text('Added to cart'), "
        "[data-testid='atc-success']"
    )

    # Item title (used in screenshot filenames)
    ITEM_TITLE = "h1.x-item-title__mainTitle, h1[class*='item-title']"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # ---------- Actions ----------

    def open(self, url: str) -> "ProductPage":
        """Navigate to the item page."""
        self.log.info(f"Opening item page: {url}")
        self.page.goto(url)
        self.wait_for_load()
        return self

    def select_random_variants(self) -> dict:
        """
        Select variants by interacting with eBay's listbox-button widgets.

        For each variant dropdown:
        - Click the button to open the listbox
        - Press ArrowDown to highlight an option
        - Press Enter to select

        Note: this picks the first option, not random. Sufficient for items
        with few choices; can be extended to random later.
        """
        buttons = self.page.locator(f"xpath={self.VARIANT_BUTTONS_XPATH}")
        count = buttons.count()

        if count == 0:
            self.log.info("No variant buttons - item has a single configuration")
            return {}

        self.log.info(f"Found {count} variant button(s)")
        chosen = {}

        for i in range(count):
            button = buttons.nth(i)
            try:
                self.log.info(f"Variant {i}: clicking button")
                button.click()

                # Wait for the listbox to open (aria-expanded becomes 'true')
                self.page.wait_for_function(
                    "el => el.getAttribute('aria-expanded') === 'true'",
                    arg=button.element_handle(),
                    timeout=3000,
                )

                # Navigate options: down then enter
                self.page.keyboard.press("ArrowDown")
                self.page.wait_for_timeout(200)
                self.page.keyboard.press("Enter")

                self.log.info(f"Variant {i}: selected first option")
                chosen[f"variant_{i}"] = "first"

                # Brief pause for the page to react
                self.page.wait_for_timeout(500)

            except Exception as e:
                self.log.warning(f"Variant {i}: selection failed - {e}")

        return chosen

    def add_to_cart(self) -> bool:
        """
        Click the 'Add to cart' button. Returns True only if eBay's
        'Added to cart' confirmation dialog appears within 5 seconds.
        """
        atc = self.page.locator(self.ADD_TO_CART_BUTTON).first

        try:
            atc.wait_for(state="visible", timeout=5000)
        except Exception:
            self.log.warning("Add-to-cart button not found - item may be unavailable")
            return False

        self.log.info("Clicking Add to cart")
        try:
            atc.click()
        except Exception as e:
            self.log.warning(f"Could not click add-to-cart: {e}")
            return False

        # Check for validation error (variant not picked)
        error = self.page.locator(self.ATC_ERROR_TEXT).first
        if error.count() > 0 and error.is_visible():
            self.log.warning(f"Add to cart blocked: {error.inner_text()}")
            return False

        # Wait for the confirmation modal
        confirmation = self.page.locator(self.ATC_SUCCESS_DIALOG).first
        try:
            confirmation.wait_for(state="visible", timeout=5000)
            self.log.info("Cart confirmation dialog appeared")
            return True
        except Exception:
            self.log.warning("No 'Added to cart' confirmation dialog after click")
            return False

    def get_item_title(self) -> str:
        """Return the item title text (best-effort, for logging/screenshots)."""
        title_el = self.page.locator(self.ITEM_TITLE).first
        if title_el.count() == 0:
            return "unknown_item"
        try:
            return title_el.inner_text(timeout=2000).strip()
        except Exception:
            return "unknown_item"

    def take_item_screenshot(self, prefix: str = "item") -> Path:
        """Save a screenshot of the item page (used per spec)."""
        title = self.get_item_title()
        # Sanitize title for filename (max 50 chars, alphanumeric + underscore)
        safe_title = "".join(c if c.isalnum() else "_" for c in title)[:50]
        return self.take_screenshot(f"{prefix}_{safe_title}")