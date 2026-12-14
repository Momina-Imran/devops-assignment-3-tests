import os
import time
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = os.getenv("BASE_URL", "http://devops-web")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1365,900")

    browser = None

    # Wait for the Selenium Chrome container to become ready.
    for attempt in range(30):
        try:
            browser = webdriver.Remote(
                command_executor=os.getenv(
                    "SELENIUM_URL",
                    "http://selenium:4444/wd/hub"
                ),
                options=options
            )
            break
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)

    yield browser

    if browser:
        browser.quit()


def open_login(driver):
    driver.get(BASE_URL)


def login(driver, email, password):
    driver.find_element(By.NAME, "email").send_keys(email)
    driver.find_element(By.NAME, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()


# 1
def test_login_page_loads(driver):
    open_login(driver)
    assert driver.find_element(By.TAG_NAME, "form").is_displayed()


# 2
def test_page_title(driver):
    open_login(driver)
    assert "DevOps Terminal" in driver.title


# 3
def test_email_field_is_visible(driver):
    open_login(driver)
    assert driver.find_element(By.NAME, "email").is_displayed()


# 4
def test_password_field_is_visible(driver):
    open_login(driver)
    assert driver.find_element(By.NAME, "password").is_displayed()


# 5
def test_email_field_has_email_type(driver):
    open_login(driver)
    field = driver.find_element(By.NAME, "email")
    assert field.get_attribute("type") == "email"


# 6
def test_password_field_is_masked(driver):
    open_login(driver)
    field = driver.find_element(By.NAME, "password")
    assert field.get_attribute("type") == "password"


# 7
def test_email_field_is_required(driver):
    open_login(driver)
    field = driver.find_element(By.NAME, "email")
    assert field.get_attribute("required") is not None


# 8
def test_password_field_is_required(driver):
    open_login(driver)
    field = driver.find_element(By.NAME, "password")
    assert field.get_attribute("required") is not None


# 9
def test_login_button_is_visible(driver):
    open_login(driver)
    button = driver.find_element(
        By.CSS_SELECTOR, "button[type='submit']"
    )
    assert button.is_displayed()


# 10
def test_custom_css_is_loaded(driver):
    open_login(driver)
    css = driver.find_element(
        By.CSS_SELECTOR, "link[href*='assets/css/app.css']"
    )
    assert css.get_attribute("href")


# 11
def test_logo_is_displayed(driver):
    open_login(driver)
    logo = driver.find_element(
        By.CSS_SELECTOR, "img"
    )
    assert logo.is_displayed()
    assert logo.get_attribute("naturalWidth") != "0"


# 12
def test_invalid_email_and_password_show_error(driver):
    open_login(driver)
    login(driver, "wrong@example.com", "wrongpassword")
    assert "Invalid" in driver.page_source or "invalid" in driver.page_source


# 13
def test_wrong_password_is_rejected(driver):
    open_login(driver)
    login(driver, "admin@localhost.com", "incorrect-password")
    assert "Invalid" in driver.page_source or "invalid" in driver.page_source


# 14
def test_sql_injection_is_rejected(driver):
    open_login(driver)
    login(driver, "admin@localhost.com", "' OR '1'='1")
    assert "Invalid" in driver.page_source or "invalid" in driver.page_source


# 15
def test_valid_login_redirects_to_home(driver):
    open_login(driver)
    login(driver, "admin@localhost.com", "devopsterminal")
    WebDriverWait(driver, 10).until(
        EC.url_contains("home.php")
    )
    assert "Logged in Successfully" in driver.page_source


# 16
def test_home_page_requires_authentication(driver):
    driver.get(BASE_URL + "/home.php")
    WebDriverWait(driver, 10).until(
        EC.url_contains("index.php")
    )
    assert "name=\"email\"" in driver.page_source
