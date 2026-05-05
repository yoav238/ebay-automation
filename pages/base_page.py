"""
pages/base_page.py

BasePage - shared parent for every Page Object in the project.

Holds the Playwright Page reference, configures default timeouts,
provides common navigation, screenshot, and logging utilities.
Page-specific locators and actions live in subclasses.
"""

from pathlib import Path
from datetime import datetime

from playwright.sync_api import Page

from config.settings import settings
from utils.logger import get_logger


class BasePage:
    """Parent class for all Page Objects."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(self.__class__.__module__)

        # Apply project-wide timeouts so subclasses don't need to
        self.page.set_default_timeout(settings.default_timeout)
        self.page.set_default_navigation_timeout(settings.navigation_timeout)

    # ---------- Navigation ----------

    def navigate(self, path: str = "") -> None:
        """
        Navigate to BASE_URL + path. Path can be empty (go to root)
        or a relative path like "/sch/i.html".
        """
        url = settings.base_url.rstrip("/") + "/" + path.lstrip("/")
        self.log.info(f"Navigating to {url}")
        self.page.goto(url)

    @property
    def current_url(self) -> str:
        return self.page.url

    def wait_for_load(self, state: str = "domcontentloaded") -> None:
        """
        Wait for the page to reach a load state.
        Options: 'load', 'domcontentloaded', 'networkidle'.
        Default 'domcontentloaded' is fast and reliable for most cases.
        """
        self.page.wait_for_load_state(state)

    # ---------- Diagnostics ----------

    def take_screenshot(self, name: str) -> Path:
        """
        Save a full-page screenshot under screenshots/.
        Filename includes timestamp to avoid collisions across runs.
        Returns the path to the saved file.
        """
        settings.screenshots_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = name.replace(" ", "_").replace("/", "_")
        path = settings.screenshots_dir / f"{timestamp}_{safe_name}.png"
        self.page.screenshot(path=str(path), full_page=True)
        self.log.info(f"Screenshot saved: {path}")
        return path