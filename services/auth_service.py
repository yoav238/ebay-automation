"""
services/auth_service.py

Authentication service.

Currently a stub - eBay permits all required operations (search, view items,
add to cart, view cart) as a guest. See README "Assumptions & Limitations".
Replace with credentialed login if a future test scenario requires it.
"""

from playwright.sync_api import Page

from utils.logger import get_logger


class AuthService:
    """Handles authentication. Stub implementation - guest mode."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(__name__)

    def login(self) -> None:
        """
        Stub: no-op login.

        eBay does not require authentication for the operations exercised
        by this test suite. This method exists to satisfy the architectural
        requirement of an auth function and to provide a clear extension
        point if real login is added later.
        """
        self.log.info("AuthService.login() - using guest mode (stub)")