package com.flipkart.base;

import com.flipkart.config.Config;
import org.openqa.selenium.By;
import org.openqa.selenium.ElementClickInterceptedException;
import org.openqa.selenium.JavascriptExecutor;
import org.openqa.selenium.Keys;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.StaleElementReferenceException;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.interactions.Actions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.File;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.function.Predicate;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Parent of every page object.
 * <p>
 * Encapsulates raw Selenium calls behind explicit-wait helpers so page objects
 * only describe <i>what</i> to do, never <i>how</i> to wait / click / read.
 */
public abstract class BasePage {
    protected static final int TIMEOUT = Config.DEFAULT_TIMEOUT;
    private static final Pattern AMOUNT = Pattern.compile("\\d[\\d,]*");

    protected final WebDriver driver;
    protected final Logger log;

    protected BasePage(WebDriver driver) {
        this.driver = driver;
        this.log = LoggerFactory.getLogger(getClass().getSimpleName());
    }

    // ----------------------------------------------------------- locators

    /** Locator for an element whose own text equals {@code text} (whitespace-normalised). */
    public static By byText(String text, String tag) {
        return By.xpath("//" + tag + "[normalize-space(text())=" + xpathLiteral(text) + "]");
    }

    public static By byText(String text) {
        return byText(text, "*");
    }

    public static By byTextContains(String text, String tag) {
        return By.xpath("//" + tag + "[contains(normalize-space(text())," + xpathLiteral(text) + ")]");
    }

    public static By byTextContains(String text) {
        return byTextContains(text, "*");
    }

    /** Quote a string for XPath, handling embedded quotes. */
    protected static String xpathLiteral(String s) {
        if (!s.contains("'")) {
            return "'" + s + "'";
        }
        if (!s.contains("\"")) {
            return "\"" + s + "\"";
        }
        List<String> parts = new ArrayList<>();
        for (String p : s.split("'", -1)) {
            parts.add("'" + p + "'");
        }
        return "concat(" + String.join(", \"'\", ", parts) + ")";
    }

    // ------------------------------------------------------------- finding

    protected WebDriverWait waitFor(int timeoutSeconds) {
        WebDriverWait w = new WebDriverWait(driver, Duration.ofSeconds(timeoutSeconds));
        w.ignoring(StaleElementReferenceException.class);
        return w;
    }

    protected WebDriverWait waitFor() {
        return waitFor(TIMEOUT);
    }

    protected WebElement find(By locator, int timeout) {
        return waitFor(timeout).until(ExpectedConditions.presenceOfElementLocated(locator));
    }

    protected WebElement find(By locator) {
        return find(locator, TIMEOUT);
    }

    /** First <i>displayed</i> element matching the locator (Flipkart renders hidden duplicates). */
    protected WebElement findVisible(By locator, int timeout) {
        return waitFor(timeout).until(d -> {
            for (WebElement el : d.findElements(locator)) {
                try {
                    if (el.isDisplayed()) {
                        return el;
                    }
                } catch (StaleElementReferenceException ignored) {
                    // re-rendered; try the next one
                }
            }
            return null;
        });
    }

    protected WebElement findVisible(By locator) {
        return findVisible(locator, TIMEOUT);
    }

    protected List<WebElement> visibleElements(By locator) {
        List<WebElement> out = new ArrayList<>();
        for (WebElement el : driver.findElements(locator)) {
            try {
                if (el.isDisplayed()) {
                    out.add(el);
                }
            } catch (StaleElementReferenceException ignored) {
                // skip
            }
        }
        return out;
    }

    protected boolean isVisible(By locator, int timeout) {
        try {
            findVisible(locator, timeout);
            return true;
        } catch (TimeoutException e) {
            return false;
        }
    }

    protected boolean isVisible(By locator) {
        return isVisible(locator, 5);
    }

    // ------------------------------------------------------------- actions

    protected void scrollTo(WebElement element) {
        js().executeScript("arguments[0].scrollIntoView({block:'center'});", element);
        sleep(300);
    }

    /** Real mouse click on the first visible match (re-located to avoid stale refs). */
    protected void click(By locator, int timeout) {
        for (int attempt = 1; attempt <= 3; attempt++) {
            try {
                WebElement el = findVisible(locator, timeout);
                scrollTo(el);
                el = findVisible(locator, timeout);
                new Actions(driver).moveToElement(el).click().perform();
                return;
            } catch (StaleElementReferenceException | ElementClickInterceptedException e) {
                log.debug("click retry {}", attempt);
                sleep(500);
            }
        }
        throw new TimeoutException("Could not click " + locator);
    }

    protected void click(By locator) {
        click(locator, TIMEOUT);
    }

    protected void clickElement(WebElement element) {
        scrollTo(element);
        try {
            new Actions(driver).moveToElement(element).click().perform();
        } catch (ElementClickInterceptedException | StaleElementReferenceException e) {
            js().executeScript("arguments[0].click();", element);
        }
    }

    public void pressEscape() {
        driver.findElement(By.tagName("body")).sendKeys(Keys.ESCAPE);
    }

    // ------------------------------------------------------------- reading

    protected String textOf(By locator, int timeout) {
        return findVisible(locator, timeout).getText().trim();
    }

    protected String textOf(By locator) {
        return textOf(locator, TIMEOUT);
    }

    /** Wait until any of {@code texts} appears in the visible body; returns the one found. */
    protected String waitForTextInPage(int timeout, String... texts) {
        return waitFor(timeout).until(d -> {
            String body = d.findElement(By.tagName("body")).getText();
            for (String t : texts) {
                if (body.contains(t)) {
                    return t;
                }
            }
            return null;
        });
    }

    protected String bodyText() {
        return driver.findElement(By.tagName("body")).getText();
    }

    /** "₹1,069" -> 1069 ; returns 0 when no number present. */
    public static int parseAmount(String text) {
        if (text == null) {
            return 0;
        }
        Matcher m = AMOUNT.matcher(text);
        return m.find() ? Integer.parseInt(m.group().replace(",", "")) : 0;
    }

    // ------------------------------------------------------------- toasts

    private static final String RECORDER_JS = String.join("\n",
            "window.__fkTexts = [];",
            "if (window.__fkObserver) window.__fkObserver.disconnect();",
            "const rec = t => { t = (t || '').trim(); if (t && t.length < 300) window.__fkTexts.push(t); };",
            "window.__fkObserver = new MutationObserver(muts => {",
            "    for (const m of muts) {",
            "        // React may reuse an open toast and just rewrite its text (characterData)",
            "        if (m.type === 'characterData') rec(m.target.textContent);",
            "        for (const n of m.addedNodes) rec(n.innerText || n.textContent);",
            "    }",
            "});",
            "window.__fkObserver.observe(document.body, {childList: true, subtree: true, characterData: true});");

    /** Record every text added to the DOM - toasts disappear after ~3 s, this never misses them. */
    protected void startToastRecorder() {
        js().executeScript(RECORDER_JS);
    }

    /** All texts captured by the recorder so far (empty if the recorder is not running). */
    protected List<String> recordedTexts() {
        Object result = js().executeScript("return window.__fkTexts || [];");
        if (!(result instanceof List<?> list)) {
            return Collections.emptyList();
        }
        List<String> out = new ArrayList<>();
        for (Object o : list) {
            out.add(String.valueOf(o));
        }
        return out;
    }

    /** Return the first recorded text satisfying {@code predicate}. */
    protected String waitForRecordedText(Predicate<String> predicate, int timeout) {
        return waitFor(timeout).until(d -> recordedTexts().stream().filter(predicate).findFirst().orElse(null));
    }

    protected String waitForRecordedText(Predicate<String> predicate) {
        return waitForRecordedText(predicate, 10);
    }

    public String saveScreenshot(String name) {
        try {
            Path dir = Paths.get(Config.SCREENSHOT_DIR);
            Files.createDirectories(dir);
            Path target = dir.resolve(name + ".png");
            File src = ((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE);
            Files.copy(src.toPath(), target, StandardCopyOption.REPLACE_EXISTING);
            return target.toString();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    // ------------------------------------------------------------- windows

    protected void switchToLatestWindow() {
        List<String> handles = new ArrayList<>(driver.getWindowHandles());
        driver.switchTo().window(handles.get(handles.size() - 1));
    }

    public String url() {
        return driver.getCurrentUrl();
    }

    // ------------------------------------------------------------- helpers

    protected JavascriptExecutor js() {
        return (JavascriptExecutor) driver;
    }

    protected static void sleep(long millis) {
        try {
            Thread.sleep(millis);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
