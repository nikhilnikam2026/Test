"""
ProductPage – product title, Add to cart, Go to cart.

Flipkart renders the Add-to-cart CTA in two variants:
  * TEXT  – a "Add to cart" button that turns into "Go to cart"
  * ICON  – a cart+ icon next to "Buy with EMI"; on click a toast
            "Item added to cart | GO TO CART" appears and the icon turns into "added".
"""

import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from base.base_page import BasePage
from config.config import Config


def _svg_with_clip(prefix: str) -> tuple:
    return (By.XPATH, f"//*[local-name()='svg'][.//*[local-name()='clipPath' and starts-with(@id,'{prefix}')]]"
                      "/ancestor::div[1]")


class ProductPage(BasePage):
    _TITLE = (By.XPATH, "//h1")
    _ADD_TO_CART_TEXT = BasePage.by_text("Add to cart", "div")
    _ADD_TO_CART_ICON = _svg_with_clip("AddToCart_")
    _ADDED_TO_CART_ICON = _svg_with_clip("AddedToCart_")
    # Assignment says "going to cart"; current UI says "Go to cart" / "GO TO CART".
    _GO_TO_CART = (By.XPATH, "//div[translate(normalize-space(text()),'GOINTCAR','gointcar')='go to cart'"
                             " or translate(normalize-space(text()),'GOINTCAR','gointcar')='going to cart']")
    _HEADER_CART = (By.XPATH, "//a[contains(@href,'viewcart')][.//span[normalize-space(text())='Cart']]"
                              " | //span[normalize-space(text())='Cart']/ancestor::a[1]")

    def wait_loaded(self):
        self.wait(30).until(lambda d: "/p/" in d.current_url)
        self.wait(30).until(lambda d: self.visible_elements(self._ADD_TO_CART_TEXT)
                            or self.visible_elements(self._ADD_TO_CART_ICON))
        self.wait(30).until(lambda d: d.execute_script("return document.readyState") == "complete")
        time.sleep(1.5)   # let React hydrate the CTA bar before clicking
        return self

    def title(self) -> str:
        return self.text_of(self._TITLE)

    def _is_added(self) -> bool:
        return bool(self.visible_elements(self._GO_TO_CART) or self.visible_elements(self._ADDED_TO_CART_ICON))

    def add_to_cart(self, attempts: int = 3) -> str:
        """Click Add to cart; return the 'go to cart' label shown afterwards."""
        self.start_toast_recorder()
        for attempt in range(1, attempts + 1):
            if self._is_added():
                break
            try:
                cta = self.wait(10).until(
                    lambda d: (self._ADD_TO_CART_TEXT if self.visible_elements(self._ADD_TO_CART_TEXT) else
                               self._ADD_TO_CART_ICON if self.visible_elements(self._ADD_TO_CART_ICON) else False))
                self.log.info("Clicking Add to cart (%s variant, attempt %s)",
                              "text" if cta is self._ADD_TO_CART_TEXT else "icon", attempt)
                self.click(cta, timeout=5)
            except TimeoutException:
                self.log.warning("Add to cart CTA re-rendering – retrying")
                continue
            try:
                self.wait(6).until(lambda d: self._is_added())
            except TimeoutException:
                continue
        # TEXT variant keeps the label on the button; ICON variant shows it in a short-lived toast.
        labels = self.visible_elements(self._GO_TO_CART)
        label = labels[0].text.strip() if labels else self.wait_for_recorded_text(
            lambda t: t.strip().lower() in ("go to cart", "going to cart"), timeout=5)
        self.log.info("Button now reads '%s'", label)
        return label

    def go_to_cart(self):
        """Open the cart with the header Cart icon (falls back to the Go-to-cart CTA)."""
        if self.visible_elements(self._HEADER_CART):
            self.click(self._HEADER_CART)
        elif self.visible_elements(self._GO_TO_CART):
            self.click(self._GO_TO_CART)
        try:
            self.wait(15).until(lambda d: "viewcart" in d.current_url)
        except TimeoutException:
            self.log.warning("Cart did not open from PDP – opening cart URL")
            self.driver.get(Config.CART_URL)
