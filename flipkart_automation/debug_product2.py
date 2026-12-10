# -*- coding: utf-8 -*-
"""Debug product page and cart selectors."""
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

# --- Search for mobile ---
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

# --- Compare for card index 10 (1-based) ---
card10 = cards[9]
ActionChains(driver).move_to_element(card10).perform()
time.sleep(0.8)
compare_spans = card10.find_elements(By.XPATH, ".//*[text()='Add to Compare']")
print(f"Compare spans in card10: {len(compare_spans)}")
for s in compare_spans:
    print(f"  tag={s.tag_name} class='{s.get_attribute('class')}' displayed={s.is_displayed()}")

# --- Product name selector ---
name_els = card10.find_elements(By.XPATH, ".//div[contains(@class,'RG5Slk')]")
print(f"Name elements (RG5Slk): {len(name_els)}")
for n in name_els:
    print(f"  text='{n.text[:80]}'")

# --- Click on 10th product ---
link = None
for a in card10.find_elements(By.XPATH, ".//a[@href]"):
    if "/p/" in (a.get_attribute("href") or ""):
        link = a; break
if not link:
    link = card10.find_elements(By.XPATH, ".//a[@href]")[0]

product_url = link.get_attribute("href")
print(f"\nOpening product: {product_url[:80]}")
driver.execute_script("window.open(arguments[0], '_blank');", product_url)
time.sleep(2)
driver.switch_to.window(driver.window_handles[-1])
time.sleep(3)

print("Product page title:", driver.title[:80])

# Find product name
print("\nProduct name elements:")
for xpath, desc in [
    ("//span[@class='B_NuCI']", "B_NuCI"),
    ("//span[contains(@class,'B_NuCI')]", "contains B_NuCI"),
    ("//h1", "h1"),
    ("//*[contains(@class,'VU-ZEz')]", "VU-ZEz"),
    ("//*[contains(@class,'yhB1nd')]", "yhB1nd"),
]:
    for el in driver.find_elements(By.XPATH, xpath)[:2]:
        t = el.text.strip()
        if t and el.is_displayed():
            print(f"  [{desc}] class='{el.get_attribute('class')[:40]}' text='{t[:80]}'")
            break

# Find price
print("\nPrice elements:")
for xpath, desc in [
    ("//*[contains(@class,'_30jeq3')]", "_30jeq3"),
    ("//*[contains(@class,'Nx9bqj')]", "Nx9bqj"),
    ("//*[contains(@class,'CEmiEU')]//div", "CEmiEU child"),
    ("//div[contains(@class,'_3I9_wc')]", "_3I9_wc"),
]:
    for el in driver.find_elements(By.XPATH, xpath)[:3]:
        t = el.text.strip()
        if t and el.is_displayed() and len(t) < 20:
            print(f"  [{desc}] class='{el.get_attribute('class')[:40]}' text='{t[:30]}'")
            break

# Find Add to Cart
print("\nAdd to Cart buttons:")
for xpath in [
    "//button[contains(text(),'Add to Cart') or contains(text(),'ADD TO CART')]",
    "//button[contains(@class,'_2KpZ6l')]",
    "//button",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:5]:
        t = el.text.strip()
        if t and el.is_displayed():
            print(f"  class='{el.get_attribute('class')[:50]}' text='{t[:50]}'")

driver.quit()
