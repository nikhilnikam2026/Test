"""
Shared pytest fixtures and hooks.
"""

import os
import sys
from datetime import datetime

import pytest

sys.path.insert(0, os.path.dirname(__file__))

from config.config import Config  # noqa: E402
from utils.driver_factory import DriverFactory  # noqa: E402


@pytest.fixture(scope="session")
def driver():
    """One browser for the whole ordered flow."""
    drv = DriverFactory.create(headless=Config.HEADLESS)
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot whenever a test step fails."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "driver" in item.fixturenames:
        drv = item.funcargs["driver"]
        os.makedirs(Config.SCREENSHOT_DIR, exist_ok=True)
        path = os.path.join(Config.SCREENSHOT_DIR, f"{item.name}_{datetime.now():%H%M%S}.png")
        try:
            drv.save_screenshot(path)
            report.sections.append(("screenshot", path))
        except Exception:
            pass
