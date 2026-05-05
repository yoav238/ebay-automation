"""
tests/test_smoke.py

Smoke tests - quickest possible checks that the framework wiring works.
"""
from tests.conftest import load_scenarios, scenario_id
import pytest

from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage


@pytest.mark.smoke
def test_home_page_loads(page):
    """Open eBay home and verify the search box is visible."""
    home = HomePage(page).open()
    search_box = home._search_input()
    assert search_box.is_visible(), "Search box should be visible on home page"


@pytest.mark.smoke
def test_search_navigates_to_results(page):
    """Searching for a term should land us on a results URL."""
    home = HomePage(page).open()
    home.search("iPhone")
    assert "ebay.com" in page.url
    assert ("sch" in page.url) or ("_nkw" in page.url), (
        f"Expected results URL, got: {page.url}"
    )


@pytest.mark.smoke
def test_search_results_extracts_items(page):
    """After a search, we should be able to extract some items under a price."""
    home = HomePage(page).open()
    home.search("shoes")

    results = SearchResultsPage(page)
    items = results.get_items_under_price(max_price=300.00)

    # We don't assert exact count - eBay results vary - but expect at least 1
    assert len(items) > 0, f"Should find at least 1 item under $300, got {len(items)}"
    # Sanity check: each item has url and price keys
    assert all("url" in i and "price" in i for i in items)
    # Sanity check: prices are actually under the limit
    assert all(i["price"] <= 300.00 for i in items)
    print(f"\nFound {len(items)} items, sample: {items[0]}")

@pytest.mark.smoke
@pytest.mark.parametrize("scenario", load_scenarios("test_data_fast.json"), ids=scenario_id)
def test_functions(page, scenario):
    """SearchService should return URLs respecting limit and price."""
    from services.search_service import SearchService
    from services.cart_service import CartService    # ← new import

    service = SearchService(page)
    urls = service.search_items_by_name_under_price(
        query=scenario["search_query"],
        max_price=scenario["max_item_price"],
        limit=scenario["max_items"],
    )
    assert isinstance(urls, list)
    assert len(urls) <= scenario["max_items"]
    assert all(isinstance(u, str) for u in urls)
    assert all("ebay.com" in u for u in urls)
    print(f"\nScenario '{scenario['name']}': got {len(urls)} URLs")
    for u in urls:
        print(f"  - {u}")

    # Now add them to the cart
    cart_service = CartService(page)                     # ← new
    added = cart_service.add_items_to_cart(urls)         # ← new
    print(f"Added {added}/{len(urls)} items to cart")
    assert added == len(urls), f"Expected to add all {len(urls)}, only added {added}"

@pytest.mark.smoke
@pytest.mark.parametrize("scenario", load_scenarios("test_data_fast.json"), ids=scenario_id)
def test_functions_all(page, scenario):
    """Full E2E: search -> add to cart -> assert total."""
    from services.search_service import SearchService
    from services.cart_service import CartService

    # 1. Search
    search = SearchService(page)
    urls = search.search_items_by_name_under_price(
        query=scenario["search_query"],
        max_price=scenario["max_item_price"],
        limit=scenario["max_items"],
    )
    assert isinstance(urls, list)
    print(f"\nScenario '{scenario['name']}': got {len(urls)} URLs")

    # 2. Add to cart
    cart = CartService(page)
    added = cart.add_items_to_cart(urls)
    print(f"Added {added}/{len(urls)} items to cart")
    assert added > 0, "No items were added to cart"

    # 3. Assert cart total within budget
    cart.assert_cart_total_not_exceeds(
        budget_per_item=scenario["max_item_price"],
        items_count=added,
    )

