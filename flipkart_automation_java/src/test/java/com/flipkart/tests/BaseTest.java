package com.flipkart.tests;

import com.flipkart.config.Config;
import com.flipkart.listeners.ScreenshotOnFailureListener;
import com.flipkart.utils.DriverFactory;
import org.openqa.selenium.WebDriver;
import org.testng.annotations.AfterClass;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.Listeners;

/**
 * One browser for the whole ordered flow (equivalent of the session-scoped pytest fixture).
 */
@Listeners(ScreenshotOnFailureListener.class)
public abstract class BaseTest {
    protected WebDriver driver;

    @BeforeClass(alwaysRun = true)
    public void startBrowser() {
        driver = DriverFactory.create(Config.HEADLESS);
    }

    @AfterClass(alwaysRun = true)
    public void quitBrowser() {
        if (driver != null) {
            driver.quit();
        }
    }

    public WebDriver getDriver() {
        return driver;
    }
}
