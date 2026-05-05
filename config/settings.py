"""
config/settings.py

Centralized configuration loader.
Reads environment variables from .env (locally) or from the OS
environment (CI). Exposes a single `settings` instance with typed
attributes for the rest of the project to use.

Usage:
    from config.settings import settings
    page.goto(settings.base_url)
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# ---------- Project paths ----------
# Resolve the project root (parent of `config/` folder)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load .env file if it exists. In CI, env vars come from the OS — no .env file
# is present, and load_dotenv() silently does nothing in that case.
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")


# ---------- Helpers ----------
def _str_to_bool(value: str) -> bool:
    """Convert common truthy strings to a real bool."""
    return value.strip().lower() in ("true", "1", "yes", "y", "on")


# ---------- Settings ----------
class Settings:
    """
    Single source of truth for all runtime configuration.
    Each attribute is read from an env var with a sensible default.
    """

    # --- Application Under Test ---
    base_url: str = os.getenv("BASE_URL", "https://www.ebay.com")

    # --- Browser ---
    browser: str = os.getenv("BROWSER", "chromium").lower()
    headless: bool = _str_to_bool(os.getenv("HEADLESS", "false"))
    slow_mo: int = int(os.getenv("SLOW_MO", "0"))

    # --- Timeouts (milliseconds) ---
    default_timeout: int = int(os.getenv("DEFAULT_TIMEOUT", "30000"))
    navigation_timeout: int = int(os.getenv("NAVIGATION_TIMEOUT", "60000"))

    # --- Test behavior ---
    default_item_limit: int = int(os.getenv("DEFAULT_ITEM_LIMIT", "4"))

    # --- Reporting ---
    screenshot_on_failure: bool = _str_to_bool(os.getenv("SCREENSHOT_ON_FAILURE", "true"))
    video_on_failure: bool = _str_to_bool(os.getenv("VIDEO_ON_FAILURE", "false"))
    trace_on_failure: bool = _str_to_bool(os.getenv("TRACE_ON_FAILURE", "true"))

    # --- Project paths (computed, not from env) ---
    project_root: Path = PROJECT_ROOT
    data_dir: Path = PROJECT_ROOT / "data"
    reports_dir: Path = PROJECT_ROOT / "reports"
    screenshots_dir: Path = PROJECT_ROOT / "screenshots"

    # --- Validation ---
    def __init__(self) -> None:
        valid_browsers = {"chromium", "firefox", "webkit"}
        if self.browser not in valid_browsers:
            raise ValueError(
                f"Invalid BROWSER='{self.browser}'. "
                f"Must be one of: {valid_browsers}"
            )


# Singleton instance imported across the project
settings = Settings()