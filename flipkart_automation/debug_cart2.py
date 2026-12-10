# -*- coding: utf-8 -*-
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
driver.get("https://www.flipkart.com/viewcart?marketplace=FLIPKART")
time.sleep(5)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1)

print("Title:", driver.title)
print("URL:", driver.current_url[:80])
print()

all_els = driver.find_elements(By.XPATH, "//*[string-length(normalize-space(text()))>10]")
seen = set()
print("--- ALL VISIBLE TEXT ---")
for el in all_els:
    try:
        if not el.is_displayed():
            continue
        t = el.text.strip()
        cls = el.get_attribute("class") or ""
        if t and t not in seen and len(t) < 200:
            seen.add(t)
            print(f"  [{el.tag_name}] .{cls[:50]!r} | {t[:100]}")
    except Exception:
        pass

driver.quit()
