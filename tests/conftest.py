"""
tests/conftest.py

Pytest fixtures for the project.

Provides the Playwright fixture chain (playwright -> browser -> context -> page)
configured from `config.settings`. Also wires up automatic screenshots on
test failure.

All fixtures defined here are available to any test in this folder
or its subfolders without needing to import them.
"""

from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page, Playwright

from config.settings import settings
from utils.logger import get_logger


log = get_logger(__name__)


# ---------- Playwright fixture chain ----------

@pytest.fixture(scope="session")
def playwright_instance() -> Playwright:
    """Start the Playwright engine once for the whole test session."""
    log.info("Starting Playwright")
    with sync_playwright() as pw:
        yield pw
    log.info("Playwright stopped")


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright) -> Browser:
    """
    Launch a single browser for the whole test session.
    Browser type and headless mode come from settings.
    """
    browser_type = getattr(playwright_instance, settings.browser)
    log.info(
        f"Launching browser: {settings.browser} "
        f"(headless={settings.headless}, slow_mo={settings.slow_mo}ms)"
    )
    browser = browser_type.launch(
        headless=settings.headless,
        slow_mo=settings.slow_mo,
    )
    yield browser
    log.info("Closing browser")
    browser.close()


@pytest.fixture
def context(browser: Browser, request: pytest.FixtureRequest) -> BrowserContext:
    """
    Fresh browser context per test (isolation).
    Optionally records video and traces if enabled in settings.
    """
    context_kwargs = {
        "viewport": {"width": 1440, "height": 900},
    }
    if settings.video_on_failure:
        context_kwargs["record_video_dir"] = str(settings.reports_dir / "videos")

    context = browser.new_context(**context_kwargs)

    if settings.trace_on_failure:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    yield context

    # On failure, save trace; otherwise discard
    if settings.trace_on_failure:
        test_failed = (
            hasattr(request.node, "rep_call")
            and request.node.rep_call.failed
        )
        if test_failed:
            traces_dir = settings.reports_dir / "traces"
            traces_dir.mkdir(parents=True, exist_ok=True)
            trace_path = traces_dir / f"{request.node.name}.zip"
            context.tracing.stop(path=str(trace_path))
            log.info(f"Trace saved: {trace_path}")
        else:
            context.tracing.stop()

    context.close()


@pytest.fixture
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Page:
    """
    Fresh page per test. Auto-screenshot on failure if configured.
    """
    page = context.new_page()
    yield page

    # Capture screenshot on failure
    if settings.screenshot_on_failure:
        test_failed = (
            hasattr(request.node, "rep_call")
            and request.node.rep_call.failed
        )
        if test_failed:
            settings.screenshots_dir.mkdir(parents=True, exist_ok=True)
            screenshot_path = settings.screenshots_dir / f"FAILED_{request.node.name}.png"
            try:
                page.screenshot(path=str(screenshot_path), full_page=True)
                log.error(f"Test failed - screenshot saved: {screenshot_path}")
            except Exception as e:
                log.error(f"Could not take failure screenshot: {e}")

    page.close()


# ---------- Hook to record test outcome ----------

@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """
    Make the test result available to fixtures via `request.node.rep_<phase>`.
    This is the standard pytest pattern for fixtures that need to know
    whether the test passed or failed.
    """
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)

# ---------- Data loaders for parametrized tests ----------

import json


def load_scenarios(filename: str) -> list[dict]:
    """
    Load test scenarios from data/<filename>.

    Used as the source for pytest.mark.parametrize. Returns a list
    of scenario dicts, each containing the inputs for one test run.
    """
    with open(settings.data_dir / filename, encoding="utf-8") as f:
        data = json.load(f)
    return data["scenarios"]


def scenario_id(scenario: dict) -> str:
    """Pretty test id for parametrize - shows in pytest -v output."""
    return scenario["name"]