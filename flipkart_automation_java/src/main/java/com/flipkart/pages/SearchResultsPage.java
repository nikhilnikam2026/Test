package com.flipkart.pages;

import com.flipkart.base.BasePage;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;

import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Result count, compare check-boxes / tray, open a product.
 */
public class SearchResultsPage extends BasePage {
    private static final By RESULT_COUNT =
            By.xpath("//span[starts-with(normalize-space(.),'Showing') and contains(.,'results for')]");
    private static final By PRODUCT_CARDS = By.xpath("//div[@data-id]");
    private static final By CARD_NAME = By.cssSelector("div.RG5Slk");
    private static final By CARD_COMPARE = By.xpath(".//label[.//span[normalize-space(text())='Add to Compare']]");
    private static final By CARD_LINK = By.xpath(".//a[contains(@href,'/p/')]");
    private static final By COMPARE_TRAY = By.xpath("//a[.//span[normalize-space(text())='COMPARE']]");

    private static final Pattern PRICE = Pattern.compile("₹\\s?[\\d,]+");
    private static final Pattern TRAY_IDS = Pattern.compile("ids=([^&]+)");

    public SearchResultsPage(WebDriver driver) {
        super(driver);
    }

    // ------------------------------------------------------------ results

    public String resultCountText() {
        return textOf(RESULT_COUNT);
    }

    /** 1-based product card on the current page. */
    private WebElement card(int index) {
        waitFor().until(d -> visibleElements(PRODUCT_CARDS).size() >= index);
        WebElement card = visibleElements(PRODUCT_CARDS).get(index - 1);
        scrollTo(card);
        return card;
    }

    public ProductCard productAt(int index) {
        WebElement card = card(index);
        List<WebElement> names = card.findElements(CARD_NAME);
        String text = card.getText();
        String name = !names.isEmpty() ? names.get(0).getText().trim() : text.split("\n")[1];
        Matcher m = PRICE.matcher(text);
        int price = m.find() ? parseAmount(m.group()) : 0;
        return new ProductCard(index, card.getAttribute("data-id"), name, price);
    }

    // ------------------------------------------------------------ compare

    /** Tick 'Add to Compare' on the card and wait until the product reaches the compare tray. */
    public ProductCard addToCompare(int index) {
        ProductCard product = productAt(index);
        clickElement(card(index).findElement(CARD_COMPARE));
        waitFor(10).until(d -> compareTrayPids().contains(product.pid()));
        log.info("Compare ticked for #{} {}", index, product.name());
        return product;
    }

    /** Product ids in the compare tray (taken from its COMPARE link: /compare?ids=A,B). */
    public List<String> compareTrayPids() {
        List<WebElement> trays = visibleElements(COMPARE_TRAY);
        if (trays.isEmpty()) {
            return Collections.emptyList();
        }
        String href = trays.get(0).getAttribute("href");
        Matcher m = TRAY_IDS.matcher(href == null ? "" : href);
        return m.find() ? Arrays.asList(m.group(1).split(",")) : Collections.emptyList();
    }

    // ------------------------------------------------------------ navigate

    /** Click the product name; Flipkart opens it in a new tab. */
    public void openProduct(int index) {
        WebElement card = card(index);
        Set<String> handles = new HashSet<>(driver.getWindowHandles());
        List<WebElement> name = card.findElements(CARD_NAME);
        WebElement target = !name.isEmpty() ? name.get(0) : card.findElement(CARD_LINK);
        clickElement(target);
        waitFor().until(d -> d.getWindowHandles().size() > handles.size() || d.getCurrentUrl().contains("/p/"));
        switchToLatestWindow();
    }
}
