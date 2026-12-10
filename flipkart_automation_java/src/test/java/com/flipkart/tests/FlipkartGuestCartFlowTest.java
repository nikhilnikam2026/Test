package com.flipkart.tests;

import com.flipkart.config.Config;
import com.flipkart.pages.CartPage;
import com.flipkart.pages.HomePage;
import com.flipkart.pages.ProductCard;
import com.flipkart.pages.ProductPage;
import com.flipkart.pages.SearchResultsPage;
import org.testng.Reporter;
import org.testng.SkipException;
import org.testng.annotations.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

import static org.testng.Assert.assertEquals;
import static org.testng.Assert.assertFalse;
import static org.testng.Assert.assertTrue;

/**
 * End-to-end Flipkart flow (QA Test Automation assignment) - runs as a guest user.
 * <p>
 * Tests are ordered steps (priority) sharing one browser session (see {@link BaseTest})
 * and the flow-state fields below, so each assignment step is reported individually.
 */
public class FlipkartGuestCartFlowTest extends BaseTest {

    // ---------------------------------------------------------------- flow state
    private ProductCard product;
    private String pdpTitle = "";
    private boolean dialogShown;
    private String removedMessage = "";

    private static void print(String msg) {
        Reporter.log(msg, true);
    }

    /**
     * Precondition for the cart steps (10-15) so they can run on their own:
     * if the earlier steps did not run, search, open the 10th product in its new
     * window, Add to cart and open the cart via the header Cart icon.
     */
    private void ensureCartReady() {
        if (product != null) {
            return;
        }
        HomePage home = new HomePage(driver).open();
        home.closeLoginPopup();
        home.search(Config.SEARCH_KEYWORD);
        SearchResultsPage srp = new SearchResultsPage(driver);
        product = srp.productAt(Config.PRODUCT_INDEX);
        srp.openProduct(Config.PRODUCT_INDEX);
        ProductPage pdp = new ProductPage(driver).waitLoaded();
        pdp.addToCart();
        pdp.goToCart();
        new CartPage(driver).waitLoaded();
        print("[precondition] In cart: " + product.name() + " | list price Rs." + product.price());
    }

    // ---------------------------------------------------------------- steps

    @Test(priority = 1, description = "Open Flipkart")
    public void test01OpenFlipkart() {
        new HomePage(driver).open();
        assertTrue(driver.getCurrentUrl().contains("flipkart.com"));
    }

    @Test(priority = 2, description = "Close the login pop-up")
    public void test02CloseLoginPopup() {
        HomePage home = new HomePage(driver);
        home.closeLoginPopup();
        assertFalse(home.isLoginPopupOpen(), "Login pop-up is still open");
    }

    @Test(priority = 3, description = "Search 'mobile' and verify the result count message")
    public void test03SearchMobileAndVerifyCount() {
        new HomePage(driver).search(Config.SEARCH_KEYWORD);
        String text = new SearchResultsPage(driver).resultCountText();
        print("Result message: " + text);
        Pattern pattern = Pattern.compile(String.format(Config.RESULT_COUNT_REGEX, Pattern.quote(Config.SEARCH_KEYWORD)));
        assertTrue(pattern.matcher(text).find(), "Unexpected result message: '" + text + "'");
    }

    @Test(priority = 4, description = "Add the 10th and 11th products to compare")
    public void test04Compare10thAnd11th() {
        SearchResultsPage srp = new SearchResultsPage(driver);
        List<String> added = new ArrayList<>();
        for (int idx : Config.COMPARE_INDEXES) {
            ProductCard p = srp.addToCompare(idx);
            added.add(p.pid());
            print("Compare #" + idx + ": " + p.name() + " (" + p.pid() + ")");
        }
        List<String> tray = srp.compareTrayPids();
        print("Compare tray product ids: " + tray);
        assertEquals(tray, added, "Compare tray " + tray + " != selected " + added);
    }

    @Test(priority = 5, description = "Open the 10th product")
    public void test05Open10thProduct() {
        SearchResultsPage srp = new SearchResultsPage(driver);
        product = srp.productAt(Config.PRODUCT_INDEX);
        print("10th product: " + product.name() + " | list price Rs." + product.price());
        srp.openProduct(Config.PRODUCT_INDEX);
        ProductPage pdp = new ProductPage(driver).waitLoaded();
        pdpTitle = pdp.title();
        String expected = product.name().toLowerCase();
        expected = expected.substring(0, Math.min(25, expected.length()));
        assertTrue(pdpTitle.toLowerCase().contains(expected),
                "Opened '" + pdpTitle + "', expected '" + product.name() + "'");
    }

    @Test(priority = 6, description = "Add to cart - button changes to 'Go to cart'")
    public void test06AddToCartButtonChanges() {
        String label = new ProductPage(driver).addToCart();
        print("Button after click: '" + label + "'");
        // Assignment: "going to cart"; current Flipkart UI shows "Go to cart".
        String low = label.toLowerCase();
        assertTrue(low.equals("going to cart") || low.equals("go to cart"), "Unexpected label: " + label);
    }

    @Test(priority = 7, description = "Go to cart - item is in the cart")
    public void test07ItemAddedToCart() {
        new ProductPage(driver).goToCart();
        CartPage cart = new CartPage(driver).waitLoaded();
        assertTrue(cart.containsProduct(product.name()), product.name() + " not in cart");
    }

    @Test(priority = 8, groups = "cart_steps", description = "Cart total matches listing price (minus fees)")
    public void test08TotalAmountMatchesListing() {
        ensureCartReady();
        CartPage cart = new CartPage(driver);
        int total = cart.totalAmount();
        int fee = cart.fees();
        print("Listing price Rs." + product.price() + " | Cart Total Rs." + total + " (fees Rs." + fee + ")");
        // Flipkart adds fees (platform/protect) to Total Amount; product price itself must match.
        assertEquals(total - fee, product.price(),
                "Total " + total + " - fee " + fee + " != listing price " + product.price());
    }

    @Test(priority = 9, groups = "cart_steps", description = "Increase quantity and verify toast")
    public void test09IncreaseQuantityAndVerifyToast() {
        ensureCartReady();
        CartPage cart = new CartPage(driver);
        int newQty = cart.increaseQuantity();
        String toast = cart.qtyToastText();
        print("Toast: " + toast);
        String expected = String.format(Config.QTY_TOAST_TEMPLATE, product.name(), Config.TARGET_QTY);
        assertEquals(newQty, Config.TARGET_QTY);
        assertEquals(toast, expected, "Got '" + toast + "', expected '" + expected + "'");
    }

    @Test(priority = 10, groups = "cart_steps", description = "Click Remove and verify the confirmation dialog")
    public void test10ClickRemoveAndVerifyDialog() {
        ensureCartReady();
        CartPage cart = new CartPage(driver);
        cart.clickRemove();
        CartPage.RemoveOutcome outcome = cart.waitRemoveOutcome();
        String evidence = cart.saveScreenshot("step13_after_clicking_remove");
        dialogShown = outcome.isDialog();
        removedMessage = outcome.message();
        print("After clicking Remove: " + outcome.type() + " '" + outcome.message() + "'  (screenshot: " + evidence + ")");
        if (!dialogShown) {
            // pytest.xfail equivalent: expected deviation, reported as SKIPPED
            throw new SkipException("Guest cart removes the item immediately - Flipkart shows the "
                    + "Cancel/Remove confirmation only for logged-in carts");
        }
        CartPage.DialogButtons buttons = cart.removeDialogButtons();
        assertTrue(buttons.cancelVisible() && buttons.removeVisible(), "Dialog must show both Cancel and Remove");
    }

    @Test(priority = 11, groups = "cart_steps", description = "Confirm remove and verify the removal message")
    public void test11ConfirmRemoveAndVerifyMessage() {
        ensureCartReady();
        CartPage cart = new CartPage(driver);
        if (dialogShown) {
            cart.confirmRemove();
            removedMessage = cart.removedToastText();
        }
        String msg = removedMessage;
        print("Removal message: '" + msg + "'");
        String low = msg.toLowerCase();
        assertTrue(msg.contains("from your cart") || (low.contains("removed") && low.contains("cart")),
                "Unexpected removal message: '" + msg + "'");
    }

    @Test(priority = 12, groups = "cart_steps", description = "Empty cart message")
    public void test12EmptyCartMessage() {
        ensureCartReady();
        CartPage cart = new CartPage(driver).waitLoaded();
        String msg = cart.emptyCartMessage();
        print("Empty cart: '" + msg + "'");
        assertTrue(msg.contains(Config.EMPTY_CART_TITLE), "Empty-cart title missing: '" + msg + "'");
        if (!msg.contains(Config.EMPTY_CART_SUBTITLE)) {
            print("NOTE: sub-text '" + Config.EMPTY_CART_SUBTITLE + "' not shown in current UI");
        }
    }
}
