package com.flipkart.pages;

import com.flipkart.base.BasePage;
import com.flipkart.config.Config;
import org.openqa.selenium.By;
import org.openqa.selenium.Keys;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;

/**
 * Open Flipkart, close the login pop-up, use the global search.
 */
public class HomePage extends BasePage {
    private static final By LOGIN_POPUP = By.cssSelector("div.mcO4kT");
    private static final By POPUP_CLOSE = By.xpath(
            "//div[contains(@class,'mcO4kT')]//*[self::button or self::span]"
                    + "[text()='✕' or contains(@class,'close') or @role='button']"
                    + " | //button[contains(@class,'qgDtD_')]");
    private static final By SEARCH_INPUT = By.cssSelector("input[name='q']");

    public HomePage(WebDriver driver) {
        super(driver);
    }

    public HomePage open() {
        log.info("Opening {}", Config.BASE_URL);
        driver.get(Config.BASE_URL);
        find(SEARCH_INPUT);
        return this;
    }

    public boolean isLoginPopupOpen() {
        String bodyCls = driver.findElement(By.tagName("body")).getAttribute("class");
        return (bodyCls != null && bodyCls.contains("fk-modal-visible")) || isVisible(LOGIN_POPUP, 1);
    }

    /** Click the ✕ on the login pop-up (Escape as fallback). Returns true if a popup was closed. */
    public boolean closeLoginPopup() {
        if (!isVisible(LOGIN_POPUP, 6)) {
            log.info("Login pop-up not shown");
            return false;
        }
        try {
            click(POPUP_CLOSE, 3);
            log.info("Clicked ✕ on login pop-up");
        } catch (TimeoutException e) {
            log.info("✕ icon not found - dismissing with Escape");
            pressEscape();
        }
        sleep(1000);
        return true;
    }

    /** Click the global search box, type the keyword and submit. */
    public void search(String keyword) {
        log.info("Searching for '{}'", keyword);
        WebElement box = findVisible(SEARCH_INPUT);
        clickElement(box);
        box = findVisible(SEARCH_INPUT);
        box.sendKeys(Keys.chord(Keys.CONTROL, "a"));
        box.sendKeys(keyword, Keys.RETURN);
        waitFor().until(d -> d.getCurrentUrl().contains("search?q="));
    }
}
