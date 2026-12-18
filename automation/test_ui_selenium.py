import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def test_create_employee_ui():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(os.getenv("BASE_URL", "http://127.0.0.1:5000"))
        form = driver.find_element(By.ID, "employeeForm")
        form.find_element(By.NAME, "name").send_keys("Selenium QA")
        form.find_element(By.NAME, "email").send_keys("selenium.qa@example.com")
        form.find_element(By.NAME, "department").send_keys("Testing")
        form.find_element(By.NAME, "salary").send_keys("35000")
        form.find_element(By.CSS_SELECTOR, "button").click()
        WebDriverWait(driver, 10).until(EC.text_to_be_present_in_element((By.ID, "employeeRows"), "Selenium QA"))
    finally:
        driver.quit()
