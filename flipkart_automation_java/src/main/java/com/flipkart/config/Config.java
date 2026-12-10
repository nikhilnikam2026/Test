package com.flipkart.config;

/**
 * Central test configuration - change test data here, not inside tests/pages.
 */
public final class Config {
    private Config() {
    }

    public static final String BASE_URL = "https://www.flipkart.com";
    public static final String CART_URL = "https://www.flipkart.com/viewcart?marketplace=FLIPKART";

    // Browser (override headless with -Dheadless=true)
    public static final boolean HEADLESS = Boolean.getBoolean("headless");
    // Optional Chrome profile folder with a logged-in Flipkart session (set env FK_CHROME_PROFILE).
    // Logged-in carts show the Cancel/Remove confirmation pop-up (step 13); guest carts do not.
    public static final String CHROME_PROFILE_DIR =
            System.getenv("FK_CHROME_PROFILE") == null ? "" : System.getenv("FK_CHROME_PROFILE");
    public static final int IMPLICIT_WAIT = 0;      // explicit waits only (mixing both causes flaky timings)
    public static final int PAGE_LOAD_TIMEOUT = 60;
    public static final int DEFAULT_TIMEOUT = 20;

    // Test data (from the assignment)
    public static final String SEARCH_KEYWORD = "mobile";
    public static final int[] COMPARE_INDEXES = {10, 11};
    public static final int PRODUCT_INDEX = 10;
    public static final int TARGET_QTY = 2;

    // Expected messages (from the assignment). %s = keyword
    public static final String RESULT_COUNT_REGEX =
            "Showing\\s+1\\s*[–-]\\s*24\\s+of\\s+[\\d,]+\\s+results\\s+for\\s+[\"“]?%s[\"”]?";
    /** %1$s = product name, %2$s = quantity. */
    public static final String QTY_TOAST_TEMPLATE = "You've changed '%1$s' QUANTITY to '%2$s'";
    public static final String EMPTY_CART_TITLE = "Missing Cart items?";
    public static final String EMPTY_CART_SUBTITLE = "Login to see the items you added previously";

    // Artefacts
    public static final String SCREENSHOT_DIR = "reports/screenshots";
}
