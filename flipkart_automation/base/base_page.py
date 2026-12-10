"""
BasePage – parent of every page object.

Encapsulates raw Selenium calls behind explicit-wait helpers so page objects
only describe *what* to do, never *how* to wait / click / read.
"""

import logging
import os
import re
import time

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import Config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


class BasePage:
    TIMEOUT = Config.DEFAULT_TIMEOUT

    def __init__(self, driver):
        self.driver = driver
        self.log = logging.getLogger(self.__class__.__name__)

    # ----------------------------------------------------------- locators
    @staticmethod
    def by_text(text: str, tag: str = "*") -> tuple:
        """Locator for an element whose own text equals `text` (whitespace-normalised)."""
        return By.XPATH, f"//{tag}[normalize-space(text())={BasePage._xpath_literal(text)}]"

    @staticmethod
    def by_text_contains(text: str, tag: str = "*") -> tuple:
        return By.XPATH, f"//{tag}[contains(normalize-space(text()),{BasePage._xpath_literal(text)})]"

    @staticmethod
    def _xpath_literal(s: str) -> str:
        """Quote a string for XPath, handling embedded quotes."""
        if "'" not in s:
            return f"'{s}'"
        if '"' not in s:
            return f'"{s}"'
        parts = s.split("'")
        return "concat(" + ", \"'\", ".join(f"'{p}'" for p in parts) + ")"

    # ------------------------------------------------------------- finding
    def wait(self, timeout=None) -> WebDriverWait:
        return WebDriverWait(
            self.driver, timeout or self.TIMEOUT,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    def find(self, locator, timeout=None):
        return self.wait(timeout).until(EC.presence_of_element_located(locator))

    def find_visible(self, locator, timeout=None):
        """First *displayed* element matching the locator (Flipkart renders hidden duplicates)."""
        def _first_visible(driver):
            for el in driver.find_elements(*locator):
                try:
                    if el.is_displayed():
                        return el
                except StaleElementReferenceException:
                    continue
            return False
        return self.wait(timeout).until(_first_visible)

    def visible_elements(self, locator):
        out = []
        for el in self.driver.find_elements(*locator):
            try:
                if el.is_displayed():
                    out.append(el)
            except StaleElementReferenceException:
                pass
        return out

    def is_visible(self, locator, timeout=5) -> bool:
        try:
            self.find_visible(locator, timeout)
            return True
        except TimeoutException:
            return False

    # ------------------------------------------------------------- actions
    def scroll_to(self, element):
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
        time.sleep(0.3)

    def click(self, locator, timeout=None):
        """Real mouse click on the first visible match (re-located to avoid stale refs)."""
        for attempt in range(3):
            try:
                el = self.find_visible(locator, timeout)
                self.scroll_to(el)
                el = self.find_visible(locator, timeout)
                ActionChains(self.driver).move_to_element(el).click().perform()
                return
            except (StaleElementReferenceException, ElementClickInterceptedException):
                self.log.debug("click retry %s", attempt + 1)
                time.sleep(0.5)
        raise TimeoutException(f"Could not click {locator}")

    def click_element(self, element):
        self.scroll_to(element)
        try:
            ActionChains(self.driver).move_to_element(element).click().perform()
        except (ElementClickInterceptedException, StaleElementReferenceException):
            self.driver.execute_script("arguments[0].click();", element)

    def press_escape(self):
        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)

    # ------------------------------------------------------------- reading
    def text_of(self, locator, timeout=None) -> str:
        return self.find_visible(locator, timeout).text.strip()

    def wait_for_text_in_page(self, *texts, timeout=None) -> str:
        """Wait until any of `texts` appears in the visible body; returns the one found."""
        def _any(driver):
            body = driver.find_element(By.TAG_NAME, "body").text
            return next((t for t in texts if t in body), False)
        return self.wait(timeout).until(_any)

    def body_text(self) -> str:
        return self.driver.find_element(By.TAG_NAME, "body").text

    @staticmethod
    def parse_amount(text: str) -> int:
        """'₹1,069' -> 1069 ; returns 0 when no number present."""
        m = re.search(r"\d[\d,]*", text or "")
        return int(m.group().replace(",", "")) if m else 0

    # ------------------------------------------------------------- toasts
    _RECORDER_JS = """
        window.__fkTexts = [];
        if (window.__fkObserver) window.__fkObserver.disconnect();
        const rec = t => { t = (t || '').trim(); if (t && t.length < 300) window.__fkTexts.push(t); };
        window.__fkObserver = new MutationObserver(muts => {
            for (const m of muts) {
                // React may reuse an open toast and just rewrite its text (characterData)
                if (m.type === 'characterData') rec(m.target.textContent);
                for (const n of m.addedNodes) rec(n.innerText || n.textContent);
            }
        });
        window.__fkObserver.observe(document.body, {childList: true, subtree: true, characterData: true});
    """

    def start_toast_recorder(self):
        """Record every text added to the DOM – toasts disappear after ~3 s, this never misses them."""
        self.driver.execute_script(self._RECORDER_JS)

    def wait_for_recorded_text(self, predicate, timeout=10) -> str:
        """Return the first recorded text satisfying `predicate`."""
        def _match(driver):
            texts = driver.execute_script("return window.__fkTexts || [];")
            return next((t for t in texts if predicate(t)), False)
        return self.wait(timeout).until(_match)

    def save_screenshot(self, name: str) -> str:
        os.makedirs(Config.SCREENSHOT_DIR, exist_ok=True)
        path = os.path.join(Config.SCREENSHOT_DIR, f"{name}.png")
        self.driver.save_screenshot(path)
        return path

    # ------------------------------------------------------------- windows
    def switch_to_latest_window(self):
        self.driver.switch_to.window(self.driver.window_handles[-1])

    @property
    def url(self) -> str:
        return self.driver.current_url
