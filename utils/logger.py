"""
utils/logger.py

Centralized logging configuration.

Any module can import `get_logger` and obtain a logger that writes
to both the console and a daily log file under reports/logs/.

Usage:
    from utils.logger import get_logger
    log = get_logger(__name__)
    log.info("Starting search")
    log.error("Cart total exceeded budget")
"""

import logging
from datetime import datetime
from pathlib import Path

from config.settings import settings


# ---------- One-time setup ----------
_LOG_DIR = settings.reports_dir / "logs"
_LOG_DIR.mkdir(parents=True, exist_ok=True)

_LOG_FILE = _LOG_DIR / f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_configured = False


def _configure_root_logger() -> None:
    """Set up the root logger once: console + file handlers."""
    global _configured
    if _configured:
        return

    formatter = logging.Formatter(fmt=_FORMAT, datefmt=_DATE_FORMAT)

    # Console handler — writes to stdout
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    # File handler — writes to reports/logs/run_TIMESTAMP.log
    file_handler = logging.FileHandler(_LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    root.addHandler(console_handler)
    root.addHandler(file_handler)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """
    Return a logger for the given name (typically `__name__`).
    On first call, sets up shared console + file handlers.
    """
    _configure_root_logger()
    return logging.getLogger(name)