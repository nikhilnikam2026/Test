"""
Diagnostic script – opens Flipkart, waits 5s, then prints:
  - All buttons visible in any popup/overlay
  - Classes of the element blocking the search input
  - Actual search input HTML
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
options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(options=options)
driver.get("https://www.flipkart.com")
time.sleep(4)  # let page fully load

print("=" * 60)
print("PAGE TITLE:", driver.title)
print("URL:", driver.current_url)
print()

# 1. Find all buttons on page
buttons = driver.find_elements(By.TAG_NAME, "button")
print(f"TOTAL BUTTONS FOUND: {len(buttons)}")
for i, btn in enumerate(buttons[:20]):
    print(f"  btn[{i}] class='{btn.get_attribute('class')}'  "
          f"text='{btn.text[:40]}'  "
          f"visible={btn.is_displayed()}")
print()

# 2. Find the search input
inputs = driver.find_elements(By.CSS_SELECTOR, "input[name='q']")
print(f"SEARCH INPUTS: {len(inputs)}")
for inp in inputs:
    print(f"  outerHTML: {driver.execute_script('return arguments[0].outerHTML;', inp)[:200]}")
    print(f"  displayed: {inp.is_displayed()}, enabled: {inp.is_enabled()}")
print()

# 3. Find any overlay / modal
modals = driver.find_elements(
    By.XPATH,
    "//*[contains(@class,'modal') or contains(@class,'popup') or contains(@class,'dialog') or contains(@class,'_2kHMtA') or contains(@class,'mcO4kT')]"
)
print(f"MODAL/OVERLAY ELEMENTS: {len(modals)}")
for m in modals[:10]:
    print(f"  tag={m.tag_name} class='{m.get_attribute('class')[:80]}'  displayed={m.is_displayed()}")
print()

# 4. Try Escape to dismiss
driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
time.sleep(1)

# Check if search input is now interactable
inputs = driver.find_elements(By.CSS_SELECTOR, "input[name='q']")
for inp in inputs:
    try:
        driver.execute_script("arguments[0].click();", inp)
        inp.send_keys("test")
        print("SEARCH INPUT INTERACTABLE AFTER ESCAPE: YES")
        inp.clear()
        break
    except Exception as e:
        print(f"SEARCH INPUT still not interactable: {e}")

driver.quit()
