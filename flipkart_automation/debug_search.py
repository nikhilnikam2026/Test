"""
Debug script – opens Flipkart, searches 'mobile', prints product card info.
"""
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-notifications")
options.add_experimental_option("excludeSwitches", ["enable-automation"])

driver = webdriver.Chrome(options=options)
driver.get("https://www.flipkart.com")
time.sleep(4)

# Close popup with Escape
print("Body class before:", driver.find_element(By.TAG_NAME,"body").get_attribute("class"))
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1.5)
print("Body class after:", driver.find_element(By.TAG_NAME,"body").get_attribute("class"))

# Search
inputs = driver.find_elements(By.CSS_SELECTOR, "input[name='q']")
for inp in inputs:
    if inp.is_displayed():
        driver.execute_script("arguments[0].focus();", inp)
        driver.execute_script("arguments[0].value = '';", inp)
        inp.send_keys("mobile")
        inp.send_keys(Keys.RETURN)
        break
time.sleep(3)

print("\nURL:", driver.current_url)
print("TITLE:", driver.title)

# Inspect result count element
print("\n--- RESULT COUNT CANDIDATES ---")
for xpath in [
    "//*[contains(text(),'results for')]",
    "//*[contains(text(),'Showing')]",
    "//span[contains(@class,'_2aTZon')]",
    "//div[contains(@class,'_2aTZon')]",
]:
    els = driver.find_elements(By.XPATH, xpath)
    for el in els[:3]:
        if el.is_displayed():
            print(f"  XPath='{xpath[:50]}'  tag={el.tag_name}  class='{el.get_attribute('class')[:60]}'  text='{el.text[:80]}'")

# Inspect product cards
print("\n--- PRODUCT CARD CANDIDATES ---")
# Try data-id
cards_dataid = driver.find_elements(By.XPATH, "//div[@data-id]")
print(f"div[data-id] count: {len(cards_dataid)}")
if cards_dataid:
    c = cards_dataid[0]
    print(f"  First card outerHTML[:300]: {driver.execute_script('return arguments[0].outerHTML;', c)[:300]}")

# Try common class patterns
for cls in ["_1AtVbE", "_2kHMtA", "tUxRFH", "_4ddWXP", "_1xHGtK", "CGtC98"]:
    els = driver.find_elements(By.XPATH, f"//div[contains(@class,'{cls}')]")
    visible = [e for e in els if e.is_displayed() and e.size['height'] > 100]
    if visible:
        print(f"  div.{cls}: {len(els)} total, {len(visible)} visible/large")
        fc = visible[0]
        # get product name inside
        links = fc.find_elements(By.XPATH, ".//a[@href]")
        print(f"    Links in first card: {len(links)}")
        for lnk in links[:3]:
            print(f"      href={lnk.get_attribute('href')[:60]}  text={lnk.text[:40]}")

# Check actual grid container
grid = driver.find_elements(By.XPATH, "//div[contains(@class,'DOjaWF') or contains(@class,'_3pLy-c') or contains(@class,'_2B099V')]")
print(f"\nGrid containers: {len(grid)}")
for g in grid[:2]:
    children = g.find_elements(By.XPATH, ".//child::*")
    print(f"  class={g.get_attribute('class')[:60]}  children={len(children)}")

driver.quit()
