# -*- coding: utf-8 -*-
"""Debug cart page elements."""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-notifications")
options.add_experimental_option("excludeSwitches", ["enable-automation"])

driver = webdriver.Chrome(options=options)

# Go to Flipkart, search, click 10th product (via direct URL)
# First, search and get a product URL
driver.get("https://www.flipkart.com")
time.sleep(4)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1.5)

inp = next((i for i in driver.find_elements(By.CSS_SELECTOR,"input[name='q']") if i.is_displayed()), None)
driver.execute_script("arguments[0].focus(); arguments[0].value='';", inp)
inp.send_keys("mobile"); inp.send_keys(Keys.RETURN)
time.sleep(3)

cards = driver.find_elements(By.XPATH, "//div[@data-id]")
print(f"Cards: {len(cards)}")

# Get the 10th card's link
card10 = cards[9]
links = card10.find_elements(By.XPATH, ".//a[@href]")
product_url = None
for a in links:
    href = a.get_attribute("href") or ""
    if "/p/" in href:
        product_url = href
        break

print(f"Product URL: {product_url[:80] if product_url else 'None'}")

# Open product in new tab
if product_url:
    driver.execute_script("window.open(arguments[0], '_blank');", product_url)
    time.sleep(2)
    driver.switch_to.window(driver.window_handles[-1])
    time.sleep(4)
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
    time.sleep(1)

    print("Product page title:", driver.title[:80])

    # Find all CTAs on the product page (broader search)
    print("\n--- ALL VISIBLE DIVs/SPANS that look like buttons ---")
    for el in driver.find_elements(By.XPATH, "//div[contains(@class,'v1zwn24') or contains(@class,'_2KpZ6l') or contains(@class,'WV4DG')]"):
        if el.is_displayed() and el.text.strip():
            print(f"  class='{el.get_attribute('class')[:60]}' text='{el.text.strip()[:60]}'")

    # Click "Buy with EMI" or "Buy Now"
    buy_btn = None
    for xpath in [
        "//div[contains(text(),'Buy with EMI') or contains(text(),'Add to Cart')]",
        "//div[contains(@class,'v1zwn21n') and contains(@class,'v1zwn24')]",
        "//div[contains(text(),'Buy now') or contains(text(),'Buy Now')]",
    ]:
        els = driver.find_elements(By.XPATH, xpath)
        for el in els:
            if el.is_displayed():
                buy_btn = el
                print(f"\nClickable button found: '{el.text.strip()[:50]}'")
                break
        if buy_btn:
            break

    if buy_btn:
        driver.execute_script("arguments[0].click();", buy_btn)
        time.sleep(3)
        print(f"After click - URL: {driver.current_url[:80]}")
        print(f"After click - Title: {driver.title[:80]}")
        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        time.sleep(1)

# Navigate to cart
driver.get("https://www.flipkart.com/viewcart")
time.sleep(3)
print(f"\n=== CART PAGE ===")
print(f"URL: {driver.current_url[:80]}")
print(f"Title: {driver.title[:80]}")

# Find cart items
print("\n--- CART ITEMS ---")
for cls in ["_3c3e7", "okI_SN", "_2cwn9O", "nJiCwR", "jM6Dn2"]:
    els = driver.find_elements(By.XPATH, f"//*[contains(@class,'{cls}')]")
    for el in els[:2]:
        if el.is_displayed() and el.text.strip():
            print(f"  cls={cls} tag={el.tag_name} text='{el.text.strip()[:100]}'")

# Total amount
print("\n--- TOTAL AMOUNT ---")
for xpath in [
    "//*[contains(text(),'Total Amount')]",
    "//*[contains(text(),'Order Total')]",
    "//*[contains(text(),'Grand Total')]",
]:
    for el in driver.find_elements(By.XPATH, xpath):
        if el.is_displayed():
            parent = driver.execute_script("return arguments[0].parentElement;", el)
            print(f"  '{xpath[:50]}': text='{el.text}' parent-text='{parent.text[:60] if parent else ''}'")

# Quantity controls
print("\n--- QUANTITY CONTROLS ---")
for xpath in [
    "//button[contains(text(),'+')]",
    "//*[contains(@class,'_23FEnt')]",
    "//span[text()='+']",
    "//*[contains(@class,'_1t-Vu6')]",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:3]:
        if el.is_displayed():
            print(f"  '{xpath[:50]}' tag={el.tag_name} class='{el.get_attribute('class')[:40]}' text='{el.text}'")

# Empty cart message
print("\n--- EMPTY CART ---")
for xpath in [
    "//*[contains(text(),'Missing Cart')]",
    "//*[contains(text(),'empty')]",
    "//*[contains(text(),'Login')]",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:3]:
        if el.is_displayed():
            print(f"  '{xpath[:50]}' text='{el.text[:80]}'  class='{el.get_attribute('class')[:40]}'")

driver.quit()
