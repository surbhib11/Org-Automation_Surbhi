# ...existing code...
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException

# Config — credentials loaded from credentials.py or env vars
LOGIN_URL = "https://partners-uat.softco.com:8443/softco/"

try:
    from credentials import USERNAME as CRED_USERNAME, PASSWORD as CRED_PASSWORD
except Exception:
    CRED_USERNAME = None
    CRED_PASSWORD = None

USERNAME = os.getenv("TEST_USER") or CRED_USERNAME or ""
PASSWORD = os.getenv("TEST_PASS") or CRED_PASSWORD or ""

# Update these selectors to match the target page
USERNAME_SELECTOR = (By.ID, "UsernameField")
PASSWORD_SELECTOR = (By.CSS_SELECTOR, "input[type='password']")
# changed selector to match the div button with id="LoginButton"
LOGIN_BUTTON_SELECTOR = (By.ID, "LoginButton")
POST_LOGIN_CHECK = (By.CSS_SELECTOR, "header")  # element present after login

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
wait = WebDriverWait(driver, 15)

try:
    driver.get(LOGIN_URL)

    username_el = wait.until(EC.visibility_of_element_located(USERNAME_SELECTOR))
    username_el.clear()
    username_el.send_keys(USERNAME)

    password_el = wait.until(EC.visibility_of_element_located(PASSWORD_SELECTOR))
    password_el.clear()
    password_el.send_keys(PASSWORD)

    # wait for the div-button to be present
    login_el = wait.until(EC.presence_of_element_located(LOGIN_BUTTON_SELECTOR))

    # attempt normal click, fallback to JS click if intercepted/not clickable
    try:
        wait.until(EC.element_to_be_clickable(LOGIN_BUTTON_SELECTOR))
        login_el.click()
    except (ElementClickInterceptedException, TimeoutException):
        # ensure visible and in view, then JS click
        driver.execute_script("arguments[0].scrollIntoView(true);", login_el)
        driver.execute_script("arguments[0].click();", login_el)

    wait.until(EC.presence_of_element_located(POST_LOGIN_CHECK))
    print("Login successful — page title:", driver.title)
finally:
    time.sleep(1)
    driver.quit()