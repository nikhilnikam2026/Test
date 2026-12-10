package com.flipkart.pages;

import com.flipkart.base.BasePage;
import com.flipkart.config.Config;
import org.openqa.selenium.By;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;

import java.util.List;

/**
 * Product title, Add to cart, Go to cart.
 * <p>
 * Flipkart renders the Add-to-cart CTA in two variants:
 * <ul>
 *   <li>TEXT - an "Add to cart" button that turns into "Go to cart"</li>
 *   <li>ICON - a cart+ icon next to "Buy with EMI"; on click a toast
 *       "Item added to cart | GO TO CART" appears and the icon turns into "added".</li>
 * </ul>
 */
public class ProductPage extends BasePage {
    private static final By TITLE = By.xpath("//h1");
    private static final By ADD_TO_CART_TEXT = byText("Add to cart", "div");
    private static final By ADD_TO_CART_ICON = svgWithClip("AddToCart_");
    private static final By ADDED_TO_CART_ICON = svgWithClip("AddedToCart_");
    // Assignment says "going to cart"; current UI says "Go to cart" / "GO TO CART".
    private static final By GO_TO_CART = By.xpath(
            "//div[translate(normalize-space(text()),'GOINTCAR','gointcar')='go to cart'"
                    + " or translate(normalize-space(text()),'GOINTCAR','gointcar')='going to cart']");
    private static final By HEADER_CART = By.xpath(
            "//a[contains(@href,'viewcart')][.//span[normalize-space(text())='Cart']]"
                    + " | //span[normalize-space(text())='Cart']/ancestor::a[1]");

    public ProductPage(WebDriver driver) {
        super(driver);
    }

    private static By svgWithClip(String prefix) {
        return By.xpath("//*[local-name()='svg'][.//*[local-name()='clipPath' and starts-with(@id,'" + prefix + "')]]"
                + "/ancestor::div[1]");
    }

    public ProductPage waitLoaded() {
        waitFor(30).until(d -> d.getCurrentUrl().contains("/p/"));
        waitFor(30).until(d -> !visibleElements(ADD_TO_CART_TEXT).isEmpty()
                || !visibleElements(ADD_TO_CART_ICON).isEmpty());
        waitFor(30).until(d -> "complete".equals(js().executeScript("return document.readyState")));
        sleep(1500);   // let React hydrate the CTA bar before clicking
        return this;
    }

    public String title() {
        return textOf(TITLE);
    }

    private boolean isAdded() {
        return !visibleElements(GO_TO_CART).isEmpty() || !visibleElements(ADDED_TO_CART_ICON).isEmpty();
    }

    public String addToCart() {
        return addToCart(3);
    }

    /** Click Add to cart; return the 'go to cart' label shown afterwards. */
    public String addToCart(int attempts) {
        startToastRecorder();
        for (int attempt = 1; attempt <= attempts; attempt++) {
            if (isAdded()) {
                break;
            }
            try {
                By cta = waitFor(10).until(d ->
                        !visibleElements(ADD_TO_CART_TEXT).isEmpty() ? ADD_TO_CART_TEXT
                                : !visibleElements(ADD_TO_CART_ICON).isEmpty() ? ADD_TO_CART_ICON : null);
                log.info("Clicking Add to cart ({} variant, attempt {})",
                        cta == ADD_TO_CART_TEXT ? "text" : "icon", attempt);
                click(cta, 5);
            } catch (TimeoutException e) {
                log.warn("Add to cart CTA re-rendering - retrying");
                continue;
            }
            try {
                waitFor(6).until(d -> isAdded());
            } catch (TimeoutException ignored) {
                // retry
            }
        }
        // TEXT variant keeps the label on the button; ICON variant shows it in a short-lived toast.
        List<WebElement> labels = visibleElements(GO_TO_CART);
        String label = !labels.isEmpty() ? labels.get(0).getText().trim()
                : waitForRecordedText(t -> {
                    String low = t.trim().toLowerCase();
                    return low.equals("go to cart") || low.equals("going to cart");
                }, 5);
        log.info("Button now reads '{}'", label);
        return label;
    }

    /** Open the cart with the header Cart icon (falls back to the Go-to-cart CTA). */
    public void goToCart() {
        if (!visibleElements(HEADER_CART).isEmpty()) {
            click(HEADER_CART);
        } else if (!visibleElements(GO_TO_CART).isEmpty()) {
            click(GO_TO_CART);
        }
        try {
            waitFor(15).until(d -> d.getCurrentUrl().contains("viewcart"));
        } catch (TimeoutException e) {
            log.warn("Cart did not open from PDP - opening cart URL");
            driver.get(Config.CART_URL);
        }
    }
}
