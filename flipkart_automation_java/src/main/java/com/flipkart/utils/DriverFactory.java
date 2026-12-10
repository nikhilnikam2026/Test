package com.flipkart.utils;

import com.flipkart.config.Config;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;

import java.time.Duration;
import java.util.List;

/**
 * Builds configured WebDriver instances (Selenium Manager resolves chromedriver).
 */
public final class DriverFactory {
    private DriverFactory() {
    }

    public static WebDriver create(String browser, boolean headless) {
        if (!"chrome".equalsIgnoreCase(browser)) {
            throw new IllegalArgumentException("Unsupported browser: " + browser);
        }
        return chrome(headless);
    }

    public static WebDriver create(boolean headless) {
        return create("chrome", headless);
    }

    private static WebDriver chrome(boolean headless) {
        ChromeOptions options = new ChromeOptions();
        if (headless) {
            options.addArguments("--headless=new", "--window-size=1920,1080");
        }
        options.addArguments("--start-maximized", "--disable-notifications", "--disable-infobars",
                "--disable-blink-features=AutomationControlled");
        if (!Config.CHROME_PROFILE_DIR.isEmpty()) {
            options.addArguments("--user-data-dir=" + Config.CHROME_PROFILE_DIR);
        }
        options.setExperimentalOption("excludeSwitches", List.of("enable-automation"));
        options.setExperimentalOption("useAutomationExtension", false);

        WebDriver driver = new ChromeDriver(options);
        driver.manage().window().maximize();
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(Config.IMPLICIT_WAIT));
        driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(Config.PAGE_LOAD_TIMEOUT));
        return driver;
    }
}
