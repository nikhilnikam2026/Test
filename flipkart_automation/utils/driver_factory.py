"""
DriverFactory – builds configured WebDriver instances (Selenium Manager resolves chromedriver).
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config.config import Config


class DriverFactory:
    @staticmethod
    def create(browser: str = "chrome", headless: bool = False):
        if browser.lower() != "chrome":
            raise ValueError(f"Unsupported browser: {browser}")
        return DriverFactory._chrome(headless)

    @staticmethod
    def _chrome(headless: bool) -> webdriver.Chrome:
        options = Options()
        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--window-size=1920,1080")
        for arg in ("--start-maximized", "--disable-notifications", "--disable-infobars",
                    "--disable-blink-features=AutomationControlled"):
            options.add_argument(arg)
        if Config.CHROME_PROFILE_DIR:
            options.add_argument(f"--user-data-dir={Config.CHROME_PROFILE_DIR}")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        driver = webdriver.Chrome(options=options)
        driver.maximize_window()
        driver.implicitly_wait(Config.IMPLICIT_WAIT)
        driver.set_page_load_timeout(Config.PAGE_LOAD_TIMEOUT)
        return driver
