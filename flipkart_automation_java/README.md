# Flipkart Selenium POM Automation (Java)

Java port of `../flipkart_automation` (Python + pytest), using Selenium 4.54, TestNG and Maven.

## Layout
| Python | Java |
|---|---|
| `config/config.py` | `src/main/java/com/flipkart/config/Config.java` |
| `utils/driver_factory.py` | `src/main/java/com/flipkart/utils/DriverFactory.java` |
| `base/base_page.py` | `src/main/java/com/flipkart/base/BasePage.java` |
| `pages/*.py` | `src/main/java/com/flipkart/pages/*.java` (+ `ProductCard` record) |
| `conftest.py` (driver fixture, screenshot hook) | `tests/BaseTest.java`, `listeners/ScreenshotOnFailureListener.java` |
| `tests/test_flipkart.py` | `tests/FlipkartGuestCartFlowTest.java` |
| `cart_ready` fixture | `ensureCartReady()` |
| `pytest.xfail(...)` | `throw new SkipException(...)` (reported as SKIPPED) |
| `-m cart_steps` | `testng-cart.xml` (group `cart_steps`) |

## Run
```
mvn test                              # full flow (testng.xml)
mvn test -DsuiteXml=testng-cart.xml   # steps 10-15 only
mvn test -Dheadless=true              # headless Chrome
```
Reports: `target/surefire-reports/index.html`; screenshots: `reports/screenshots/`.
Chrome driver is resolved by Selenium Manager (no WebDriverManager needed).
