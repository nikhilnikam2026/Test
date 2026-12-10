"""
CartPage – cart contents, price details, quantity, remove, empty-cart state.
"""

import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from base.base_page import BasePage
from config.config import Config


class CartPage(BasePage):
    _REMOVE = BasePage.by_text("Remove", "div")
    _RETRY = BasePage.by_text("Retry", "div")
    _QTY_DROPDOWN = (By.XPATH, "//div[starts-with(normalize-space(text()),'Qty:')]")
    _QTY_PLUS = (By.XPATH, "//button[normalize-space(.)='+'] | //div[normalize-space(text())='+']")
    _TOTAL_AMOUNT_LABEL = BasePage.by_text("Total Amount")
    _FEE_LABELS = (By.XPATH, "//div[contains(normalize-space(text()),'Fee')]")
    _DIALOG_CANCEL = (By.XPATH, "//*[normalize-space(text())='Cancel' or normalize-space(text())='CANCEL']")
    _DIALOG = (By.XPATH, "//*[@role='dialog' or @aria-modal='true']"
                         " | //*[contains(text(),'Are you sure') or contains(text(),'want to remove')]")
    _DIALOG_REMOVE = (By.XPATH, "//*[normalize-space(text())='REMOVE' or normalize-space(text())='Remove']")
    _ANY_TOAST = (By.XPATH, "//*[contains(text(),\"You've changed\") or contains(text(),'added to cart')]")
    _EMPTY_TITLE =BasePage.by_text_contains(Config.EMPTY_CART_TITLE)

    # ------------------------------------------------------------- loading
    def open(self):
        self.driver.get(Config.CART_URL)
        return self.wait_loaded()

    def wait_loaded(self, timeout: int = 40):
        """Wait for cart items or empty state; click 'Retry' on Flipkart's transient error page."""
        end = time.time() + timeout
        while time.time() < end:
            body = self.body_text()
            if "Remove" in body or Config.EMPTY_CART_TITLE in body:
                time.sleep(1)
                return self
            if "Something went wrong" in body:
                self.log.warning("Cart error page – clicking Retry")
                try:
                    self.click(self._RETRY, timeout=3)
                except TimeoutException:
                    self.driver.refresh()
            time.sleep(1)
        raise TimeoutException("Cart page did not load")

    def contains_product(self, name: str) -> bool:
        return self.is_visible(self.by_text(name), timeout=5)

    # ------------------------------------------------------------- prices
    def _amount_next_to(self, label_locator) -> int:
        return self._amount_next_to_element(self.find_visible(label_locator))

    def _amount_next_to_element(self, label) -> int:
        """Price details rows are 'label ... ₹value' – read the amount in the label's row."""
        row = label.find_element(By.XPATH, "./ancestor::div[contains(.,'₹')][1]")
        return self.parse_amount(row.text.replace(label.text, ""))

    def total_amount(self) -> int:
        return self._amount_next_to(self._TOTAL_AMOUNT_LABEL)

    def fees(self) -> int:
        """Sum of all fee rows in Price Details (Platform Fee, Protect Promise Fee, ...)."""
        return sum(self._amount_next_to_element(lbl) for lbl in self.visible_elements(self._FEE_LABELS))

    # ------------------------------------------------------------- quantity
    def quantity(self) -> int:
        return self.parse_amount(self.text_of(self._QTY_DROPDOWN))

    def increase_quantity(self) -> int:
        """Increase qty by 1 – uses '+' when present, else Flipkart's 'Qty' dropdown."""
        target = self.quantity() + 1
        self.start_toast_recorder()
        if self.is_visible(self._QTY_PLUS, timeout=2):
            self.click(self._QTY_PLUS)
        else:
            self.click(self._QTY_DROPDOWN)
            self.click((By.XPATH, f"//div[normalize-space(text())='{target}']"), timeout=5)
        self.wait().until(lambda d: self.quantity() == target)
        return target

    def qty_toast_text(self) -> str:
        return self.wait_for_recorded_text(lambda t: "QUANTITY" in t and "\n" not in t)

    # ------------------------------------------------------------- remove
    @staticmethod
    def _is_removed_message(text: str) -> bool:
        low = text.lower()
        return "\n" not in text and "cart" in low and ("removed" in low or "from your cart" in low)

    def click_remove(self):
        # Flipkart shows one toast at a time – let the quantity toast close first.
        try:
            self.wait(10).until(lambda d: not self.visible_elements(self._ANY_TOAST))
        except TimeoutException:
            self.log.warning("Previous toast still visible")
        self.start_toast_recorder()
        self.click(self._REMOVE)

    def wait_remove_outcome(self, timeout: int = 10) -> tuple[str, str]:
        """After 'Remove': ('dialog', '') if a confirmation opened, else ('toast', <message>)."""
        def _outcome(d):
            if self.visible_elements(self._DIALOG_CANCEL) or self.visible_elements(self._DIALOG):
                return "dialog", ""
            texts = d.execute_script("return window.__fkTexts || [];")
            msg = next((t for t in texts if self._is_removed_message(t)), None)
            return ("toast", msg) if msg else False
        try:
            return self.wait(timeout).until(_outcome)
        except TimeoutException:
            seen = self.driver.execute_script("return window.__fkTexts || 'recorder lost';")
            raise TimeoutException(f"No dialog/removal message after Remove. Recorded texts: {seen}")

    def remove_dialog_buttons(self) -> tuple[bool, bool]:
        """(cancel_visible, remove_visible) of the confirmation dialog."""
        cancel = self.is_visible(self._DIALOG_CANCEL, timeout=3)
        remove = cancel and self.is_visible(self._DIALOG_REMOVE, timeout=1)
        return cancel, remove

    def confirm_remove(self):
        self.start_toast_recorder()
        self.click_element(self.visible_elements(self._DIALOG_REMOVE)[-1])

    def removed_toast_text(self) -> str:
        return self.wait_for_recorded_text(self._is_removed_message)

    # ------------------------------------------------------------- empty
    def empty_cart_message(self) -> str:
        title = self.find_visible(self._EMPTY_TITLE, timeout=15)
        block = title.find_element(By.XPATH, "./ancestor::div[2]")
        return block.text.strip()
