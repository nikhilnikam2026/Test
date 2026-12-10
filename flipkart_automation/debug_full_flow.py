# -*- coding: utf-8 -*-
"""Debug full flow: search -> compare -> click -> buy -> cart."""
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

# 1. Homepage
driver.get("https://www.flipkart.com")
time.sleep(4)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1.5)

# 2. Search
inp = next((i for i in driver.find_elements(By.CSS_SELECTOR,"input[name='q']") if i.is_displayed()), None)
driver.execute_script("arguments[0].focus(); arguments[0].value='';", inp)
inp.send_keys("mobile"); inp.send_keys(Keys.RETURN)
time.sleep(3)

cards = driver.find_elements(By.XPATH, "//div[@data-id]")
print(f"Cards: {len(cards)}")

# 3. Compare 10 and 11
for idx in [9, 10]:  # 0-based: index 9 = 10th, 10 = 11th
    card = cards[idx]
    ActionChains(driver).move_to_element(card).perform()
    time.sleep(0.5)
    compare_els = card.find_elements(By.XPATH, ".//*[normalize-space(text())='Add to Compare']")
    for el in compare_els:
        if el.is_displayed():
            driver.execute_script("arguments[0].click();", el)
            print(f"Compare clicked for card {idx+1}")
            time.sleep(0.5)
            break

# 4. Click 10th product (new tab)
card10 = cards[9]
links = card10.find_elements(By.XPATH, ".//a[@href]")
product_url = None
for a in links:
    href = a.get_attribute("href") or ""
    if "/p/" in href: product_url = href; break
print(f"Opening: {product_url[:60] if product_url else 'None'}")

driver.execute_script("window.open(arguments[0], '_blank');", product_url)
time.sleep(2)
driver.switch_to.window(driver.window_handles[-1])
time.sleep(4)
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1)

print(f"Product: {driver.title[:60]}")

# 5. Find and click Buy button
buy_btn = None
for xpath in [
    "//button[contains(text(),'Add to Cart') or contains(text(),'ADD TO CART')]",
    "//div[contains(@class,'v1zwn21n') and contains(@class,'v1zwn24') and contains(text(),'Buy with EMI')]",
    "//div[contains(@class,'v1zwn21s') and contains(@class,'v1zwn24')]",
]:
    for el in driver.find_elements(By.XPATH, xpath):
        if el.is_displayed():
            buy_btn = el; break
    if buy_btn: break

if buy_btn:
    print(f"Buy button: '{buy_btn.text.strip()[:40]}'")
    driver.execute_script("arguments[0].click();", buy_btn)
    time.sleep(3)
    print(f"After click URL: {driver.current_url[:80]}")
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
    time.sleep(1)

# 6. Navigate to cart
print(f"\nNavigating to cart...")
# Try cart nav link first
cart_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='viewcart']")
print(f"Cart nav links: {len(cart_links)}")
for lnk in cart_links[:3]:
    print(f"  href={lnk.get_attribute('href')[:60]}  text={lnk.text.strip()[:20]}")

# Click first cart link
if cart_links:
    driver.execute_script("arguments[0].click();", cart_links[0])
    time.sleep(3)
else:
    driver.get("https://www.flipkart.com/viewcart?marketplace=FLIPKART")
    time.sleep(3)

print(f"Cart URL: {driver.current_url[:80]}")
print(f"Cart title: {driver.title[:60]}")
print()

# Check if product is in cart
page_src = driver.page_source.lower()
print(f"Product in page src: {'samsung' in page_src or 'vivo' in page_src}")
print()

# Print ALL visible text on cart
print("=== CART PAGE CONTENT ===")
all_els = driver.find_elements(By.XPATH, "//*[string-length(normalize-space(text()))>3]")
seen = set()
for el in all_els:
    try:
        if not el.is_displayed(): continue
        t = el.text.strip()
        cls = el.get_attribute("class") or ""
        if t and t not in seen and len(t) < 200:
            seen.add(t)
            print(f"  [{el.tag_name}] .{cls[:35]!r} | {t[:100]}")
    except: pass

# Find all buttons
print("\n=== ALL BUTTONS ===")
for b in driver.find_elements(By.TAG_NAME, "button"):
    if b.is_displayed():
        print(f"  class='{b.get_attribute('class')[:50]}' text='{b.text.strip()[:40]}'")

# Find qty controls
print("\n=== QUANTITY CONTROLS ===")
for xpath in [
    "//*[contains(@class,'_23FEnt')]",
    "//*[contains(@class,'ezFvDR')]",
    "//button[contains(@class,'_23FEnt')]",
    "//*[contains(@class,'qty') or contains(@class,'Qty') or contains(@class,'quantity')]",
    "//input[@type='number']",
]:
    for el in driver.find_elements(By.XPATH, xpath)[:3]:
        print(f"  found: tag={el.tag_name} class='{el.get_attribute('class')[:50]}' displayed={el.is_displayed()} text='{el.text.strip()[:20]}'")

driver.quit()
