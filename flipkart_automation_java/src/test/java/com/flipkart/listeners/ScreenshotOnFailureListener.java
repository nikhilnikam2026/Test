package com.flipkart.listeners;

import com.flipkart.config.Config;
import com.flipkart.tests.BaseTest;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;
import org.testng.ITestListener;
import org.testng.ITestResult;
import org.testng.Reporter;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;

/**
 * Save a screenshot whenever a test step fails.
 */
public class ScreenshotOnFailureListener implements ITestListener {
    private static final DateTimeFormatter STAMP = DateTimeFormatter.ofPattern("HHmmss");

    @Override
    public void onTestFailure(ITestResult result) {
        if (!(result.getInstance() instanceof BaseTest test) || test.getDriver() == null) {
            return;
        }
        WebDriver driver = test.getDriver();
        try {
            Path dir = Paths.get(Config.SCREENSHOT_DIR);
            Files.createDirectories(dir);
            Path target = dir.resolve(result.getMethod().getMethodName() + "_" + LocalTime.now().format(STAMP) + ".png");
            File src = ((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE);
            Files.copy(src.toPath(), target, StandardCopyOption.REPLACE_EXISTING);
            Reporter.setCurrentTestResult(result);
            Reporter.log("Screenshot: " + target.toAbsolutePath(), true);
        } catch (Exception ignored) {
            // never mask the real failure
        }
    }
}
