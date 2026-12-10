package com.flipkart.pages;

import com.flipkart.base.BasePage;
import com.flipkart.config.Config;
import org.openqa.selenium.By;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;

import java.util.List;

/**
 * Cart contents, price details, quantity, remove, empty-cart state.
 */
public class CartPage extends BasePage {
    private static final By REMOVE = byText("Remove", "div");
    private static final By RETRY = byText("Retry", "div");
    private static final By QTY_DROPDOWN = By.xpath("//div[starts-with(normalize-space(text()),'Qty:')]");
    private static final By QTY_PLUS = By.xpath("//button[normalize-space(.)='+'] | //div[normalize-space(text())='+']");
    private static final By TOTAL_AMOUNT_LABEL = byText("Total Amount");
    private static final By FEE_LABELS = By.xpath("//div[contains(normalize-space(text()),'Fee')]");
    private static final By DIALOG_CANCEL = By.xpath("//*[normalize-space(text())='Cancel' or normalize-space(text())='CANCEL']");
    private static final By DIALOG = By.xpath("//*[@role='dialog' or @aria-modal='true']"
            + " | //*[contains(text(),'Are you sure') or contains(text(),'want to remove')]");
    private static final By DIALOG_REMOVE = By.xpath("//*[normalize-space(text())='REMOVE' or normalize-space(text())='Remove']");
    private static final By ANY_TOAST = By.xpath("//*[contains(text(),\"You've changed\") or contains(text(),'added to cart')]");
    private static final By EMPTY_TITLE = byTextContains(Config.EMPTY_CART_TITLE);

    /** Result of clicking Remove: a confirmation dialog, or a toast with its message. */
    public record RemoveOutcome(String type, String message) {
        public boolean isDialog() {
            return "dialog".equals(type);
        }
    }

    /** Cancel / Remove buttons of the confirmation dialog. */
    public record DialogButtons(boolean cancelVisible, boolean removeVisible) {
    }

    public CartPage(WebDriver driver) {
        super(driver);
    }

    // ------------------------------------------------------------- loading

    public CartPage open() {
        driver.get(Config.CART_URL);
        return waitLoaded();
    }

    public CartPage waitLoaded() {
        return waitLoaded(40);
    }

    /** Wait for cart items or empty state; click 'Retry' on Flipkart's transient error page. */
    public CartPage waitLoaded(int timeoutSeconds) {
        long end = System.currentTimeMillis() + timeoutSeconds * 1000L;
        while (System.currentTimeMillis() < end) {
            String body = bodyText();
            if (body.contains("Remove") || body.contains(Config.EMPTY_CART_TITLE)) {
                sleep(1000);
                return this;
            }
            if (body.contains("Something went wrong")) {
                log.warn("Cart error page - clicking Retry");
                try {
                    click(RETRY, 3);
                } catch (TimeoutException e) {
                    driver.navigate().refresh();
                }
            }
            sleep(1000);
        }
        throw new TimeoutException("Cart page did not load");
    }

    public boolean containsProduct(String name) {
        return isVisible(byText(name), 5);
    }

    // ------------------------------------------------------------- prices

    private int amountNextTo(By labelLocator) {
        return amountNextTo(findVisible(labelLocator));
    }

    /** Price details rows are 'label ... ₹value' - read the amount in the label's row. */
    private int amountNextTo(WebElement label) {
        WebElement row = label.findElement(By.xpath("./ancestor::div[contains(.,'₹')][1]"));
        return parseAmount(row.getText().replace(label.getText(), ""));
    }

    public int totalAmount() {
        return amountNextTo(TOTAL_AMOUNT_LABEL);
    }

    /** Sum of all fee rows in Price Details (Platform Fee, Protect Promise Fee, ...). */
    public int fees() {
        int sum = 0;
        for (WebElement lbl : visibleElements(FEE_LABELS)) {
            sum += amountNextTo(lbl);
        }
        return sum;
    }

    // ------------------------------------------------------------- quantity

    public int quantity() {
        return parseAmount(textOf(QTY_DROPDOWN));
    }

    /** Increase qty by 1 - uses '+' when present, else Flipkart's 'Qty' dropdown. */
    public int increaseQuantity() {
        int target = quantity() + 1;
        startToastRecorder();
        if (isVisible(QTY_PLUS, 2)) {
            click(QTY_PLUS);
        } else {
            click(QTY_DROPDOWN);
            click(By.xpath("//div[normalize-space(text())='" + target + "']"), 5);
        }
        waitFor().until(d -> quantity() == target);
        return target;
    }

    public String qtyToastText() {
        return waitForRecordedText(t -> t.contains("QUANTITY") && !t.contains("\n"));
    }

    // ------------------------------------------------------------- remove

    private static boolean isRemovedMessage(String text) {
        String low = text.toLowerCase();
        return !text.contains("\n") && low.contains("cart")
                && (low.contains("removed") || low.contains("from your cart"));
    }

    public void clickRemove() {
        // Flipkart shows one toast at a time - let the quantity toast close first.
        try {
            waitFor(10).until(d -> visibleElements(ANY_TOAST).isEmpty());
        } catch (TimeoutException e) {
            log.warn("Previous toast still visible");
        }
        startToastRecorder();
        click(REMOVE);
    }

    public RemoveOutcome waitRemoveOutcome() {
        return waitRemoveOutcome(10);
    }

    /** After 'Remove': dialog if a confirmation opened, else toast with its message. */
    public RemoveOutcome waitRemoveOutcome(int timeout) {
        try {
            return waitFor(timeout).until(d -> {
                if (!visibleElements(DIALOG_CANCEL).isEmpty() || !visibleElements(DIALOG).isEmpty()) {
                    return new RemoveOutcome("dialog", "");
                }
                return recordedTexts().stream()
                        .filter(CartPage::isRemovedMessage)
                        .findFirst()
                        .map(msg -> new RemoveOutcome("toast", msg))
                        .orElse(null);
            });
        } catch (TimeoutException e) {
            Object seen = js().executeScript("return window.__fkTexts || 'recorder lost';");
            throw new TimeoutException("No dialog/removal message after Remove. Recorded texts: " + seen);
        }
    }

    public DialogButtons removeDialogButtons() {
        boolean cancel = isVisible(DIALOG_CANCEL, 3);
        boolean remove = cancel && isVisible(DIALOG_REMOVE, 1);
        return new DialogButtons(cancel, remove);
    }

    public void confirmRemove() {
        startToastRecorder();
        List<WebElement> buttons = visibleElements(DIALOG_REMOVE);
        clickElement(buttons.get(buttons.size() - 1));
    }

    public String removedToastText() {
        return waitForRecordedText(CartPage::isRemovedMessage);
    }

    // ------------------------------------------------------------- empty

    public String emptyCartMessage() {
        WebElement title = findVisible(EMPTY_TITLE, 15);
        WebElement block = title.findElement(By.xpath("./ancestor::div[2]"));
        return block.getText().trim();
    }
}
