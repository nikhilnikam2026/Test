# -*- coding: utf-8 -*-
"""Deep debug of product detail page."""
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

# Go directly to a known product page
url = "https://www.flipkart.com/vivo-t5-lite-44w-5g-wave-blue-128-gb/p/itm5420c578ec2df"
driver.get(url)
time.sleep(5)

# Close popup if any
try:
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
    time.sleep(1)
except: pass

print("Title:", driver.title[:80])

# --- All buttons ---
print("\n--- BUTTONS ---")
for b in driver.find_elements(By.TAG_NAME, "button"):
    t = b.text.strip()
    c = b.get_attribute("class") or ""
    if b.is_displayed():
        print(f"  class='{c[:60]}'  text='{t[:60]}'")

# --- Price candidates ---
print("\n--- PRICE CANDIDATES ---")
for cls in ["Nx9bqj", "_30jeq3", "CEmiEU", "_3I9_wc", "hl05au", "b5Nx8I", "yRaY8j"]:
    els = driver.find_elements(By.XPATH, f"//*[contains(@class,'{cls}')]")
    for el in els[:2]:
        t = el.text.strip()
        if t and el.is_displayed() and len(t) < 50:
            print(f"  cls={cls} tag={el.tag_name} text='{t[:40]}'")

# Try currency symbol
els = driver.find_elements(By.XPATH, "//*[contains(text(),'\u20b9')]")
print(f"\nElements with Rs symbol: {len(els)}")
for el in els[:5]:
    if el.is_displayed():
        print(f"  tag={el.tag_name} class='{el.get_attribute('class')[:50]}' text='{el.text[:40]}'")

# --- Add to Cart area ---
print("\n--- ADD TO CART ---")
# Look for div/span acting as buttons
for xpath in [
    "//*[contains(text(),'Add to Cart') or contains(text(),'ADD TO CART')]",
    "//*[contains(text(),'Buy Now') or contains(text(),'BUY NOW')]",
    "//div[@role='button']",
    "//a[contains(@class,'_2KpZ6l')]",
    "//*[contains(@class,'WV4DG') or contains(@class,'_2U9uOA')]",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:3]:
        if el.is_displayed():
            print(f"  xpath='{xpath[:50]}' tag={el.tag_name} class='{el.get_attribute('class')[:50]}' text='{el.text[:60]}'")

# --- Scroll down and re-check ---
driver.execute_script("window.scrollBy(0, 400);")
time.sleep(1)
print("\n--- BUTTONS AFTER SCROLL ---")
for b in driver.find_elements(By.TAG_NAME, "button"):
    if b.is_displayed():
        print(f"  class='{b.get_attribute('class')[:60]}'  text='{b.text.strip()[:60]}'")

driver.quit()
