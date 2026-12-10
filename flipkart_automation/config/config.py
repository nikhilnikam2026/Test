"""
Central test configuration – change test data here, not inside tests/pages.
"""

import os


class Config:
    BASE_URL = "https://www.flipkart.com"
    CART_URL = "https://www.flipkart.com/viewcart?marketplace=FLIPKART"

    # Browser
    HEADLESS = False
    # Optional Chrome profile folder with a logged-in Flipkart session (set env FK_CHROME_PROFILE).
    # Logged-in carts show the Cancel/Remove confirmation pop-up (step 13); guest carts do not.
    CHROME_PROFILE_DIR = os.getenv("FK_CHROME_PROFILE", "")
    IMPLICIT_WAIT = 0          # explicit waits only (mixing both causes flaky timings)
    PAGE_LOAD_TIMEOUT = 60
    DEFAULT_TIMEOUT = 20

    # Test data (from the assignment)
    SEARCH_KEYWORD = "mobile"
    COMPARE_INDEXES = (10, 11)
    PRODUCT_INDEX = 10
    TARGET_QTY = 2

    # Expected messages (from the assignment)
    RESULT_COUNT_REGEX = r"Showing\s+1\s*[–-]\s*24\s+of\s+[\d,]+\s+results\s+for\s+[\"“]?{kw}[\"”]?"
    QTY_TOAST_TEMPLATE = "You've changed '{name}' QUANTITY to '{qty}'"
    EMPTY_CART_TITLE = "Missing Cart items?"
    EMPTY_CART_SUBTITLE = "Login to see the items you added previously"

    # Artefacts
    SCREENSHOT_DIR = "reports/screenshots"
