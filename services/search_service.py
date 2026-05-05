"""
services/search_service.py

Implements the first required function: searchItemsByNameUnderPrice.

Orchestrates HomePage (to perform the search) and SearchResultsPage
(to filter, extract, and paginate). Returns a list of item URLs
matching the price condition.
"""

from typing import List

from playwright.sync_api import Page

from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage
from utils.logger import get_logger


class SearchService:
    """Service layer for search-and-filter use cases."""

    # Safety cap: how many pagination pages we'll traverse before giving up.
    # Prevents infinite loops if "Next" exists but doesn't actually advance.
    MAX_PAGES = 10

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(__name__)

    def search_items_by_name_under_price(
        self,
        query: str,
        max_price: float,
        limit: int = 5,
    ) -> List[str]:
        """
        Search for items by name and collect URLs of items priced <= max_price.

        Behavior:
        - Performs search via HomePage
        - Applies UI price filter if available (best-effort)
        - Extracts items via XPath, filtering by price
        - Paginates if fewer than `limit` items found and Next exists
        - Returns up to `limit` URLs (may return fewer, including 0)

        Args:
            query: Search term (e.g., "shoes")
            max_price: Maximum item price (inclusive)
            limit: Max number of URLs to return

        Returns:
            List of item URLs (length 0 to `limit`).
        """
        self.log.info(
            f"searchItemsByNameUnderPrice(query={query!r}, "
            f"max_price={max_price}, limit={limit})"
        )

        # 1. Perform the search
        HomePage(self.page).open().search(query)

        # 2. We're now on the results page
        results_page = SearchResultsPage(self.page)

        # 3. Apply UI price filter if available (best-effort - we'll
        #    also filter manually during extraction as a safety net)
        results_page.apply_max_price_filter(max_price)

        # 4. Collect items, paginating if needed
        collected_urls: List[str] = []
        pages_visited = 0

        while len(collected_urls) < limit and pages_visited < self.MAX_PAGES:
            pages_visited += 1
            self.log.info(
                f"Scanning results page {pages_visited} "
                f"(have {len(collected_urls)}/{limit} so far)"
            )

            items = results_page.get_items_under_price(max_price)
            for item in items:
                if item["url"] not in collected_urls:
                    collected_urls.append(item["url"])
                    if len(collected_urls) >= limit:
                        break

            if len(collected_urls) >= limit:
                break

            # Need more - try pagination
            if not results_page.has_next_page():
                self.log.info("No more pages available - stopping")
                break
            results_page.go_to_next_page()

        result = collected_urls[:limit]
        self.log.info(
            f"searchItemsByNameUnderPrice complete: "
            f"returned {len(result)} URLs"
        )
        return result
