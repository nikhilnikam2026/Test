"""
HomePage – open Flipkart, close the login pop-up, use the global search.
"""

import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from base.base_page import BasePage
from config.config import Config


class HomePage(BasePage):
    _LOGIN_POPUP = (By.CSS_SELECTOR, "div.mcO4kT")
    _POPUP_CLOSE = (By.XPATH, "//div[contains(@class,'mcO4kT')]//*[self::button or self::span][text()='✕' or contains(@class,'close') or @role='button']"
                              " | //button[contains(@class,'qgDtD_')]")
    _SEARCH_INPUT = (By.CSS_SELECTOR, "input[name='q']")

    def open(self):
        self.log.info("Opening %s", Config.BASE_URL)
        self.driver.get(Config.BASE_URL)
        self.find(self._SEARCH_INPUT)
        return self

    def is_login_popup_open(self) -> bool:
        body_cls = self.driver.find_element(By.TAG_NAME, "body").get_attribute("class") or ""
        return "fk-modal-visible" in body_cls or self.is_visible(self._LOGIN_POPUP, timeout=1)

    def close_login_popup(self) -> bool:
        """Click the ✕ on the login pop-up (Escape as fallback). Returns True if a popup was closed."""
        if not self.is_visible(self._LOGIN_POPUP, timeout=6):
            self.log.info("Login pop-up not shown")
            return False
        try:
            self.click(self._POPUP_CLOSE, timeout=3)
            self.log.info("Clicked ✕ on login pop-up")
        except TimeoutException:
            self.log.info("✕ icon not found – dismissing with Escape")
            self.press_escape()
        time.sleep(1)
        return True

    def search(self, keyword: str):
        """Click the global search box, type the keyword and submit."""
        self.log.info("Searching for '%s'", keyword)
        box = self.find_visible(self._SEARCH_INPUT)
        self.click_element(box)
        box = self.find_visible(self._SEARCH_INPUT)
        box.send_keys(Keys.CONTROL, "a")
        box.send_keys(keyword, Keys.RETURN)
        self.wait().until(lambda d: "search?q=" in d.current_url)
