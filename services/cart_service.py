"""
services/cart_service.py

Implements addItemsToCart - the second required function.

Iterates over a list of item URLs, opens each, selects random variants
if required, clicks Add to cart, screenshots the page, and (per spec)
returns to the previous page before the next item.

One bad URL doesn't kill the batch - failures are logged, and the
service continues with the remaining items.
"""

from typing import List

from playwright.sync_api import Page

from pages.product_page import ProductPage
from utils.logger import get_logger


class CartService:
    """Service for cart operations - addItemsToCart."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(__name__)

    def add_items_to_cart(self, urls: List[str]) -> int:
        """
        Add the given items to the cart.

        Args:
            urls: list of eBay item URLs to add.

        Returns:
            The number of items successfully added (may be < len(urls)
            if some items failed). Per spec, individual failures don't
            abort the batch.
        """
        self.log.info(f"addItemsToCart - {len(urls)} URL(s)")
        added = 0

        for index, url in enumerate(urls, start=1):
            self.log.info(f"--- Item {index}/{len(urls)} ---")
            try:
                product = ProductPage(self.page).open(url)
                title = product.get_item_title()
                self.log.info(f"Title: {title}")

                chosen = product.select_random_variants()
                if chosen:
                    self.log.info(f"Variants chosen: {chosen}")

                success = product.add_to_cart()
                product.take_item_screenshot(f"item_{index}")

                if success:
                    added += 1
                    self.log.info(f"Item {index} added successfully")
                else:
                    self.log.warning(f"Item {index} could not be added: {url}")

                # Per spec: return to previous (search) page before next item
                try:
                    self.page.go_back()
                    self.page.wait_for_load_state("domcontentloaded", timeout=10000)
                except Exception as e:
                    self.log.warning(f"Could not go back: {e}")

            except Exception as e:
                self.log.warning(f"Item {index} failed: {e}")

        self.log.info(f"addItemsToCart complete: {added}/{len(urls)} added")
        return added

    def assert_cart_total_not_exceeds(
        self,
        budget_per_item: float,
        items_count: int,
    ) -> None:
        """
        Open the cart, read the subtotal, and assert it does not exceed
        budget_per_item * items_count. Saves a screenshot of the cart.

        Raises:
            AssertionError: if cart subtotal > threshold
        """
        threshold = budget_per_item * items_count
        self.log.info(
            f"assertCartTotalNotExceeds(budget_per_item={budget_per_item}, "
            f"items_count={items_count}) - threshold={threshold}"
        )

        from pages.cart_page import CartPage

        cart = CartPage(self.page).open()
        cart.take_screenshot("cart_assertion")
        subtotal = cart.get_subtotal()

        self.log.info(f"Cart subtotal: {subtotal}, threshold: {threshold}")

        assert subtotal <= threshold, (
            f"Cart subtotal {subtotal} exceeds threshold {threshold} "
            f"(={budget_per_item} per item x {items_count} items)"
        )

        self.log.info(f"Assertion passed: {subtotal} <= {threshold}")