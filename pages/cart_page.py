"""
pages/cart_page.py

Page Object for the eBay shopping cart.

Responsibilities:
- Navigate to the cart
- Read the subtotal as a float (currency-stripped)
- Take a screenshot/trace of the cart for the assertion function

Does NOT decide whether the total is acceptable - that's the service's job.
"""

from playwright.sync_api import Page

from pages.base_page import BasePage
from utils.price_parser import parse_price


class CartPage(BasePage):
    """eBay shopping cart - read subtotal."""

    # ---------- Locators ----------
    # Click the header cart icon - preserves session unlike a direct goto
    CART_HEADER_LINK = "div.gh-cart a.gh-flyout__target"

    SUBTOTAL_VALUE = "[data-test-id='SUBTOTAL']"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # ---------- Actions ----------

    def open(self) -> "CartPage":
        """
        Open the cart by clicking the header cart icon.
        Direct navigation to cart.ebay.com loses the guest session,
        so we click the link the same way a user would.
        """
        self.log.info("Opening cart via header cart icon")
        cart_link = self.page.locator(self.CART_HEADER_LINK).first
        cart_link.wait_for(state="visible", timeout=5000)
        cart_link.click()
        self.wait_for_load()
        # Validation step
        summary = self.page.locator('[data-test-id="cart-summary"]')
        summary.wait_for(state="visible", timeout=5000)

        assert summary.is_visible(), "Cart page did not load correctly"

        self.log.info(f"Cart page loaded successfully: {self.page.url}")
        self.log.info(f"Cart page URL: {self.page.url}")
        return self

    def get_subtotal(self) -> float:
        """
        Read the cart subtotal as a float.

        Returns 0.0 if the cart is empty (the subtotal element may not
        appear, or shows 0).
        """
        subtotal_el = self.page.locator(self.SUBTOTAL_VALUE).first

        try:
            subtotal_el.wait_for(state="visible", timeout=5000)
        except Exception:
            self.log.warning("Subtotal element not visible - cart may be empty")
            return 0.0

        try:
            text = subtotal_el.inner_text(timeout=2000).strip()
            self.log.info(f"Cart subtotal raw text: {text!r}")
            value = parse_price(text)
            self.log.info(f"Cart subtotal parsed: {value}")
            return value
        except Exception as e:
            self.log.warning(f"Could not parse cart subtotal: {e}")
            return 0.0