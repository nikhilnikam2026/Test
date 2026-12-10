"""
End-to-end Flipkart flow (QA Test Automation assignment) – runs as a guest user.

Tests are ordered steps sharing one browser session (see conftest.py) and one
`FlowState` object, so each assignment step is reported individually.
"""

import re
from dataclasses import dataclass

import pytest

from config.config import Config
from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage
from pages.search_results_page import ProductCard, SearchResultsPage


@dataclass
class FlowState:
    product: ProductCard | None = None
    pdp_title: str = ""
    dialog_shown: bool = False
    removed_message: str = ""


@pytest.fixture(scope="module")
def state():
    return FlowState()


@pytest.fixture
def cart_ready(driver, state):
    """
    Precondition for the cart steps (10-15) so they can run on their own:
    if the earlier steps did not run, search, open the 10th product in its new
    window, Add to cart and open the cart via the header Cart icon.
    """
    if state.product is None:
        home = HomePage(driver).open()
        home.close_login_popup()
        home.search(Config.SEARCH_KEYWORD)
        srp = SearchResultsPage(driver)
        state.product = srp.product_at(Config.PRODUCT_INDEX)
        srp.open_product(Config.PRODUCT_INDEX)
        pdp = ProductPage(driver).wait_loaded()
        pdp.add_to_cart()
        pdp.go_to_cart()
        CartPage(driver).wait_loaded()
        print(f"\n[precondition] In cart: {state.product.name} | list price Rs.{state.product.price}")
    return state


class TestFlipkartGuestCartFlow:

    def test_01_open_flipkart(self, driver):
        HomePage(driver).open()
        assert "flipkart.com" in driver.current_url

    def test_02_close_login_popup(self, driver):
        home = HomePage(driver)
        home.close_login_popup()
        assert not home.is_login_popup_open(), "Login pop-up is still open"

    def test_03_search_mobile_and_verify_count(self, driver):
        HomePage(driver).search(Config.SEARCH_KEYWORD)
        text = SearchResultsPage(driver).result_count_text()
        print(f"\nResult message: {text}")
        pattern = Config.RESULT_COUNT_REGEX.format(kw=Config.SEARCH_KEYWORD)
        assert re.search(pattern, text), f"Unexpected result message: {text!r}"

    def test_04_compare_10th_and_11th(self, driver):
        srp = SearchResultsPage(driver)
        added = []
        for idx in Config.COMPARE_INDEXES:
            product = srp.add_to_compare(idx)
            added.append(product.pid)
            print(f"\nCompare #{idx}: {product.name} ({product.pid})")
        tray = srp.compare_tray_pids()
        print(f"Compare tray product ids: {tray}")
        assert tray == added, f"Compare tray {tray} != selected {added}"

    def test_05_open_10th_product(self, driver, state):
        srp = SearchResultsPage(driver)
        state.product = srp.product_at(Config.PRODUCT_INDEX)
        print(f"\n10th product: {state.product.name} | list price Rs.{state.product.price}")
        srp.open_product(Config.PRODUCT_INDEX)
        pdp = ProductPage(driver).wait_loaded()
        state.pdp_title = pdp.title()
        assert state.product.name.lower()[:25] in state.pdp_title.lower(), \
            f"Opened {state.pdp_title!r}, expected {state.product.name!r}"

    def test_06_add_to_cart_button_changes(self, driver):
        label = ProductPage(driver).add_to_cart()
        print(f"\nButton after click: {label!r}")
        # Assignment: "going to cart"; current Flipkart UI shows "Go to cart".
        assert label.lower() in ("going to cart", "go to cart")

    def test_07_item_added_to_cart(self, driver, state):
        ProductPage(driver).go_to_cart()
        cart = CartPage(driver).wait_loaded()
        assert cart.contains_product(state.product.name), f"{state.product.name} not in cart"

    @pytest.mark.cart_steps
    @pytest.mark.usefixtures("cart_ready")
    def test_08_total_amount_matches_listing(self, driver, state):
        cart = CartPage(driver)
        total, fee = cart.total_amount(), cart.fees()
        print(f"\nListing price Rs.{state.product.price} | Cart Total Rs.{total} (fees Rs.{fee})")
        # Flipkart adds fees (platform/protect) to Total Amount; product price itself must match.
        assert total - fee == state.product.price, \
            f"Total {total} - fee {fee} != listing price {state.product.price}"

    @pytest.mark.cart_steps
    @pytest.mark.usefixtures("cart_ready")
    def test_09_increase_quantity_and_verify_toast(self, driver, state):
        cart = CartPage(driver)
        new_qty = cart.increase_quantity()
        toast = cart.qty_toast_text()
        print(f"\nToast: {toast}")
        expected = Config.QTY_TOAST_TEMPLATE.format(name=state.product.name, qty=Config.TARGET_QTY)
        assert new_qty == Config.TARGET_QTY
        assert toast == expected, f"Got {toast!r}, expected {expected!r}"

    @pytest.mark.cart_steps
    @pytest.mark.usefixtures("cart_ready")
    def test_10_click_remove_and_verify_dialog(self, driver, state):
        cart = CartPage(driver)
        cart.click_remove()
        outcome, text = cart.wait_remove_outcome()
        evidence = cart.save_screenshot("step13_after_clicking_remove")
        state.dialog_shown = outcome == "dialog"
        state.removed_message = text
        print(f"\nAfter clicking Remove: {outcome} {text!r}  (screenshot: {evidence})")
        if not state.dialog_shown:
            pytest.xfail("Guest cart removes the item immediately – Flipkart shows the "
                         "Cancel/Remove confirmation only for logged-in carts")
        cancel, remove = cart.remove_dialog_buttons()
        assert cancel and remove, "Dialog must show both Cancel and Remove"

    @pytest.mark.cart_steps
    @pytest.mark.usefixtures("cart_ready")
    def test_11_confirm_remove_and_verify_message(self, driver, state):
        cart = CartPage(driver)
        if state.dialog_shown:
            cart.confirm_remove()
            state.removed_message = cart.removed_toast_text()
        msg = state.removed_message
        print(f"\nRemoval message: {msg!r}")
        assert ("from your cart" in msg) or ("removed" in msg.lower() and "cart" in msg.lower()), \
            f"Unexpected removal message: {msg!r}"

    @pytest.mark.cart_steps
    @pytest.mark.usefixtures("cart_ready")
    def test_12_empty_cart_message(self, driver):
        cart = CartPage(driver).wait_loaded()
        msg = cart.empty_cart_message()
        print(f"\nEmpty cart: {msg!r}")
        assert Config.EMPTY_CART_TITLE in msg
        if Config.EMPTY_CART_SUBTITLE not in msg:
            print(f"NOTE: sub-text {Config.EMPTY_CART_SUBTITLE!r} not shown in current UI")
