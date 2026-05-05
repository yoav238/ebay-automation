"""
tests/test_smoke.py

Single smoke/E2E test for the required assignment flow:
searchItemsByNameUnderPrice -> addItemsToCart -> assertCartTotalNotExceeds
"""

import pytest

from tests.conftest import load_scenarios, scenario_id
from services.search_service import SearchService
from services.cart_service import CartService


@pytest.mark.smoke
@pytest.mark.parametrize(
    "scenario",
    load_scenarios("test_data_fast.json"),
    ids=scenario_id,
)
def test_ebay_required_flow(page, scenario):
    """
    Full required flow:
    1. Search items by name under max price
    2. Add returned URLs to cart
    3. Assert cart total does not exceed allowed budget
    """

    search_service = SearchService(page)
    cart_service = CartService(page)

    urls = search_service.search_items_by_name_under_price(
        query=scenario["search_query"],
        max_price=scenario["max_item_price"],
        limit=scenario["max_items"],
    )

    assert isinstance(urls, list), "Search should return a list"
    assert len(urls) > 0, "Search should return at least one item URL"
    assert len(urls) <= scenario["max_items"], (
        f"Expected at most {scenario['max_items']} URLs, got {len(urls)}"
    )
    assert all(isinstance(url, str) for url in urls), "All returned items should be URLs"
    assert all("ebay.com" in url for url in urls), "All URLs should belong to eBay"

    added_count = cart_service.add_items_to_cart(urls)

    assert added_count > 0, "At least one item should be added to cart"
    assert added_count <= len(urls), (
        f"Added count cannot exceed searched URLs: added {added_count}, urls {len(urls)}"
    )

    cart_service.assert_cart_total_not_exceeds(
        budget_per_item=scenario["max_item_price"],
        items_count=added_count,
    )
