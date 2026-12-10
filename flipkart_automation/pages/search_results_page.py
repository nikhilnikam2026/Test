"""
SearchResultsPage – result count, compare check-boxes / tray, open a product.
"""

import re
from dataclasses import dataclass

from selenium.webdriver.common.by import By

from base.base_page import BasePage


@dataclass
class ProductCard:
    """Value object describing a product as seen on the listing page."""
    index: int
    pid: str
    name: str
    price: int


class SearchResultsPage(BasePage):
    _RESULT_COUNT = (By.XPATH, "//span[starts-with(normalize-space(.),'Showing') and contains(.,'results for')]")
    _PRODUCT_CARDS = (By.XPATH, "//div[@data-id]")
    _CARD_NAME = (By.CSS_SELECTOR, "div.RG5Slk")
    _CARD_COMPARE = (By.XPATH, ".//label[.//span[normalize-space(text())='Add to Compare']]")
    _CARD_LINK = (By.XPATH, ".//a[contains(@href,'/p/')]")
    _COMPARE_TRAY = (By.XPATH, "//a[.//span[normalize-space(text())='COMPARE']]")

    # ------------------------------------------------------------ results
    def result_count_text(self) -> str:
        return self.text_of(self._RESULT_COUNT)

    def _card(self, index: int):
        """1-based product card on the current page."""
        self.wait().until(lambda d: len(self.visible_elements(self._PRODUCT_CARDS)) >= index)
        card = self.visible_elements(self._PRODUCT_CARDS)[index - 1]
        self.scroll_to(card)
        return card

    def product_at(self, index: int) -> ProductCard:
        card = self._card(index)
        names = card.find_elements(*self._CARD_NAME)
        name = names[0].text.strip() if names else card.text.split("\n")[1]
        price_match = re.search(r"₹\s?[\d,]+", card.text)
        price = self.parse_amount(price_match.group()) if price_match else 0
        return ProductCard(index, card.get_attribute("data-id"), name, price)

    # ------------------------------------------------------------ compare
    def add_to_compare(self, index: int) -> ProductCard:
        """Tick 'Add to Compare' on the card and wait until the product reaches the compare tray."""
        product = self.product_at(index)
        self.click_element(self._card(index).find_element(*self._CARD_COMPARE))
        self.wait(10).until(lambda d: product.pid in self.compare_tray_pids())
        self.log.info("Compare ticked for #%s %s", index, product.name)
        return product

    def compare_tray_pids(self) -> list[str]:
        """Product ids in the compare tray (taken from its COMPARE link: /compare?ids=A,B)."""
        trays = self.visible_elements(self._COMPARE_TRAY)
        if not trays:
            return []
        m = re.search(r"ids=([^&]+)", trays[0].get_attribute("href") or "")
        return m.group(1).split(",") if m else []

    # ------------------------------------------------------------ navigate
    def open_product(self, index: int):
        """Click the product name; Flipkart opens it in a new tab."""
        card = self._card(index)
        handles = set(self.driver.window_handles)
        name = card.find_elements(*self._CARD_NAME)
        target = name[0] if name else card.find_element(*self._CARD_LINK)
        self.click_element(target)
        self.wait().until(lambda d: len(d.window_handles) > len(handles) or "/p/" in d.current_url)
        self.switch_to_latest_window()
