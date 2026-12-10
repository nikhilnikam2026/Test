# -*- coding: utf-8 -*-
"""Find Add to Cart on product page."""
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
driver.get("https://www.flipkart.com/vivo-t5-lite-44w-5g-wave-blue-128-gb/p/itm5420c578ec2df")
time.sleep(5)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1)

# Find all clickable elements mentioning cart
print("=== Elements mentioning 'cart' or 'Cart' ===")
for el in driver.find_elements(By.XPATH, "//*[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'cart')]"):
    if el.is_displayed():
        print(f"  tag={el.tag_name} class='{el.get_attribute('class')[:60]}' text='{el.text[:60]}'")

# All interactable elements that could be CTA buttons
print("\n=== All div/span with role=button ===")
for el in driver.find_elements(By.XPATH, "//*[@role='button']"):
    if el.is_displayed():
        print(f"  tag={el.tag_name} class='{el.get_attribute('class')[:60]}' text='{el.text[:60]}'")

# All anchors that could be buy/cart
print("\n=== Anchor tags ===")
for el in driver.find_elements(By.XPATH, "//a"):
    t = el.text.strip()
    if t and el.is_displayed() and len(t) < 50:
        print(f"  href='{(el.get_attribute('href') or '')[:60]}' class='{el.get_attribute('class')[:40]}' text='{t[:50]}'")

# Any element in the action area (buy section)
print("\n=== Elements with class containing 'VU' or 'WV' or 'col-' ===")
for cls in ["VU-ZEz", "WV4DG", "CODtPX", "EXYmyp", "ezeKDP", "pdp"]:
    els = driver.find_elements(By.XPATH, f"//*[contains(@class,'{cls}')]")
    for el in els[:2]:
        if el.is_displayed():
            t = el.text.strip()
            print(f"  cls={cls} tag={el.tag_name} class='{el.get_attribute('class')[:60]}' text='{t[:80]}'")

# Scroll down more and check
driver.execute_script("window.scrollBy(0, 600);")
time.sleep(1)
print("\n=== After scroll - elements with 'cart' in text ===")
for el in driver.find_elements(By.XPATH, "//*[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'cart') or contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'buy')]"):
    if el.is_displayed():
        print(f"  tag={el.tag_name} class='{el.get_attribute('class')[:60]}' text='{el.text[:60]}'")

# Print page source snippet containing "cart"
page_src = driver.page_source
idx = page_src.lower().find("add to cart")
if idx != -1:
    print(f"\nPage source around 'add to cart': ...{page_src[max(0,idx-100):idx+200]}...")
else:
    print("\n'Add to Cart' NOT found in page source!")
    idx2 = page_src.lower().find("add to")
    if idx2 != -1:
        print(f"'Add to' found: ...{page_src[max(0,idx2-50):idx2+150]}...")

driver.quit()
