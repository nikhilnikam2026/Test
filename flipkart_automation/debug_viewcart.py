# -*- coding: utf-8 -*-
"""Debug the actual cart page when product is in it."""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains

options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-notifications")
options.add_experimental_option("excludeSwitches", ["enable-automation"])

driver = webdriver.Chrome(options=options)

# Replicate the full flow
driver.get("https://www.flipkart.com")
time.sleep(4)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1.5)

# Search
inp = next((i for i in driver.find_elements(By.CSS_SELECTOR,"input[name='q']") if i.is_displayed()), None)
driver.execute_script("arguments[0].focus(); arguments[0].value='';", inp)
inp.send_keys("mobile"); inp.send_keys(Keys.RETURN)
time.sleep(3)

cards = driver.find_elements(By.XPATH, "//div[@data-id]")
print(f"Cards: {len(cards)}")

# Click product 10
card10 = cards[9]
links = card10.find_elements(By.XPATH, ".//a[@href]")
product_url = None
for a in links:
    href = a.get_attribute("href") or ""
    if "/p/" in href:
        product_url = href; break
print(f"Product URL: {product_url[:80] if product_url else 'None'}")

driver.execute_script("window.open(arguments[0], '_blank');", product_url)
time.sleep(2)
driver.switch_to.window(driver.window_handles[-1])
time.sleep(4)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1)

print("Product:", driver.title[:60])

# Click "Buy with EMI"
buy_btn = None
for xpath in [
    "//div[contains(@class,'v1zwn21n') and contains(@class,'v1zwn24') and contains(text(),'Buy with EMI')]",
    "//div[contains(@class,'v1zwn21s') and contains(@class,'v1zwn24')]",
]:
    for el in driver.find_elements(By.XPATH, xpath):
        if el.is_displayed():
            buy_btn = el; break
    if buy_btn: break

if buy_btn:
    print(f"Clicking: '{buy_btn.text.strip()}'")
    driver.execute_script("arguments[0].click();", buy_btn)
    time.sleep(3)
    print(f"After click URL: {driver.current_url[:80]}")

# Navigate to cart
driver.get("https://www.flipkart.com/viewcart?exploreMode=TRUE&preference=FLIPKART")
time.sleep(3)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1)

print(f"\nCart URL: {driver.current_url[:80]}")
print(f"Cart title: {driver.title}")
print()

# Print ALL visible text
print("=== ALL VISIBLE TEXT ON CART PAGE ===")
all_els = driver.find_elements(By.XPATH, "//*[string-length(normalize-space(text()))>3]")
seen = set()
for el in all_els:
    try:
        if not el.is_displayed(): continue
        t = el.text.strip()
        cls = el.get_attribute("class") or ""
        if t and t not in seen and len(t) < 200:
            seen.add(t)
            print(f"  [{el.tag_name}] .{cls[:40]!r} | {t[:100]}")
    except: pass

# Find + and - buttons
print("\n=== QTY CONTROLS ===")
for xpath in [
    "//button",
    "//span[text()='+' or text()='-']",
    "//*[contains(@class,'_23FEnt') or contains(@class,'ezFvDR')]",
    "//*[@aria-label='increase' or @aria-label='decrease']",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:5]:
        if el.is_displayed():
            print(f"  {xpath[:50]} | tag={el.tag_name} class='{el.get_attribute('class')[:40]}' text='{el.text.strip()[:20]}'")

# Find remove button
print("\n=== REMOVE BUTTONS ===")
for xpath in [
    "//*[normalize-space(text())='Remove' or normalize-space(text())='REMOVE']",
    "//*[contains(@class,'remove') or contains(@class,'Remove')]",
    "//button[contains(@class,'_1YokD2')]",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:3]:
        if el.is_displayed():
            print(f"  {xpath[:50]} | tag={el.tag_name} class='{el.get_attribute('class')[:40]}' text='{el.text.strip()[:20]}'")

# Total amount
print("\n=== TOTAL AMOUNT ===")
for xpath in [
    "//*[contains(text(),'Total')]",
    "//*[contains(text(),'Amount')]",
    "//*[contains(text(),'Order')]",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:3]:
        if el.is_displayed():
            print(f"  {xpath[:50]} | text='{el.text.strip()[:60]}'")

driver.quit()
