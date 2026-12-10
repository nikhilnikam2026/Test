"""
Debug: product card internals, compare checkbox, product page elements, cart.
"""
import time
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
driver.get("https://www.flipkart.com")
time.sleep(4)

# Close popup
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1.5)

# Search
inp = None
for i in driver.find_elements(By.CSS_SELECTOR, "input[name='q']"):
    if i.is_displayed():
        inp = i; break
driver.execute_script("arguments[0].focus(); arguments[0].value='';", inp)
inp.send_keys("mobile")
inp.send_keys(Keys.RETURN)
time.sleep(3)

# --- Product card internals ---
cards = driver.find_elements(By.XPATH, "//div[@data-id]")
print(f"Product cards: {len(cards)}")
if cards:
    c = cards[0]
    # Print first 1000 chars of HTML
    html = driver.execute_script("return arguments[0].outerHTML;", c)
    print("First card HTML[:1200]:")
    print(html[:1200])
    print()

    # Find all text-containing elements
    print("Text elements inside first card:")
    for el in c.find_elements(By.XPATH, ".//*[string-length(text())>5]"):
        t = el.text.strip()
        if t and len(t) < 200:
            cls = el.get_attribute("class") or ""
            print(f"  tag={el.tag_name} class='{cls[:50]}'  text='{t[:80]}'")

    # Hover and find compare
    print("\nHovering over card and looking for compare checkbox:")
    ActionChains(driver).move_to_element(c).perform()
    time.sleep(0.8)
    checkboxes = c.find_elements(By.XPATH, ".//input[@type='checkbox']")
    spans_compare = c.find_elements(By.XPATH, ".//*[contains(text(),'Compare') or contains(text(),'compare')]")
    print(f"  Checkboxes: {len(checkboxes)}")
    print(f"  Compare-text elements: {len(spans_compare)}")
    for sc in spans_compare:
        print(f"    tag={sc.tag_name} class='{sc.get_attribute('class')[:40]}'  text={sc.text}  visible={sc.is_displayed()}")

# --- Click first product and inspect product page ---
print("\n--- PRODUCT PAGE ---")
links = cards[0].find_elements(By.XPATH, ".//a[@href]")
print(f"Links in first card: {len(links)}")
# Click the main product link (open in same tab if possible, else new tab)
product_url = None
for lnk in links:
    href = lnk.get_attribute("href") or ""
    if "/p/" in href or "pid=" in href:
        product_url = href
        break
if not product_url and links:
    product_url = links[0].get_attribute("href")

print(f"Opening product URL: {product_url[:80]}")
driver.execute_script(f"window.open('{product_url}', '_blank');")
time.sleep(2)
driver.switch_to.window(driver.window_handles[-1])
time.sleep(3)

print("Product page title:", driver.title[:80])
# Find product name
for xpath in [
    "//span[contains(@class,'B_NuCI')]",
    "//h1[contains(@class,'yhB1nd')]",
    "//span[@class='B_NuCI']",
    "//*[contains(@class,'VU-ZEz')]",
    "//h1",
]:
    els = driver.find_elements(By.XPATH, xpath)
    for el in els[:2]:
        if el.is_displayed() and el.text.strip():
            print(f"  Product name via '{xpath[:40]}': '{el.text[:80]}'  class='{el.get_attribute('class')[:40]}'")
            break

# Find price
for xpath in [
    "//*[contains(@class,'_30jeq3')]",
    "//*[contains(@class,'Nx9bqj')]",
    "//*[contains(@class,'CEmiEU')]",
    "//div[@class='_30jeq3 _16Jk6d']",
]:
    els = driver.find_elements(By.XPATH, xpath)
    for el in els[:2]:
        if el.is_displayed() and el.text.strip():
            print(f"  Price via '{xpath[:40]}': '{el.text[:40]}'  class='{el.get_attribute('class')[:40]}'")
            break

# Find Add to Cart button
print("\nAdd to Cart buttons:")
for xpath in [
    "//button[contains(text(),'Add to Cart') or contains(text(),'ADD TO CART')]",
    "//button[contains(@class,'_2KpZ6l')]",
]:
    els = driver.find_elements(By.XPATH, xpath)
    for el in els[:3]:
        if el.is_displayed():
            print(f"  '{xpath[:50]}': text='{el.text[:50]}'  class='{el.get_attribute('class')[:50]}'")

driver.quit()
