import os
import random
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import (
    ElementNotInteractableException,
    StaleElementReferenceException,
    WebDriverException,
    TimeoutException,
    NoSuchElementException,
)
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

# Try importing fake_useragent with fallback
try:
    from fake_useragent import UserAgent
except ImportError:
    print("Error: 'fake_useragent' module not found. Installing it now...")
    try:
        import pip
        pip.main(["install", "fake-useragent"])
        from fake_useragent import UserAgent
    except:
        print("Failed to install 'fake_useragent'. Using default user-agent.")
        UserAgent = None

# Setup logging
logging.basicConfig(
    filename="job_applications.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# Define credentials (use environment variables for security)
EMAIL = os.getenv("JOB_EMAIL", "nehagst961@gmail.com")
PASSWORD = os.getenv("JOB_PASSWORD", "Neha@123!")

# Define QA Automation profile data
PROFILE_DATA = {
    "name": "Neha Sharma",
    "email": EMAIL,
    "phone": "8728188686",  # Updated phone number (verify correctness)
    "city": "Phnom Penh",
    "country": "Cambodia",
    "resume": os.path.join(os.path.dirname(__file__), "Neha_QA_ Updated CV.pdf"),
    "experience": "5+ years of experience in manual and automation testing across finance, gaming, and healthcare domains.",
    "skills": [
        "Selenium WebDriver",
        "Cypress",
        "Playwright",
        "Appium",
        "RestAssured",
        "Postman",
        "JMeter",
        "LoadRunner",
        "Burp Suite",
        "Python",
        "JavaScript",
        "MySQL",
        "PostgreSQL",
        "GitHub Actions",
        "Jenkins",
        "Jira",
        "TestRail",
        "Bugzilla",
    ],
    "education": "MBA, AKTU, UP, India, 2019; BCA, CCSU, UP, India, 2017",
    "job_title": "Software Tester / Quality Analyst",
    "years_experience": "5",
    "numeric_years_experience": "5",
    "certifications": "NA",
    "languages": "English, Hindi",
}

# Verify resume file exists
if not os.path.exists(PROFILE_DATA["resume"]):
    logging.error(f"Resume file not found: {PROFILE_DATA['resume']}")
    raise FileNotFoundError(f"Resume file not found: {PROFILE_DATA['resume']}")

# Browser setup
options = webdriver.ChromeOptions()
if UserAgent:
    options.add_argument(f"user-agent={UserAgent().random}")
else:
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
options.add_argument("--start-maximized")
options.add_argument("--disable-webrtc")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])

driver = None
wait = None
filled_fields = set()

# === HELPER FUNCTIONS ===
def initialize_driver():
    global driver, wait
    try:
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        wait = WebDriverWait(driver, 15)
        logging.info("WebDriver initialized successfully")
        return True
    except WebDriverException as e:
        logging.error(f"Failed to initialize WebDriver: {e}")
        return False

def check_for_captcha():
    try:
        captcha = driver.find_element(By.XPATH, "//iframe[contains(@src, 'captcha')]")
        logging.warning("CAPTCHA detected! Please solve manually.")
        time.sleep(30)
        return True
    except:
        return False

def check_for_lock():
    try:
        lock_message = driver.find_element(
            By.XPATH, "//*[contains(text(), 'account restricted') or contains(text(), 'temporarily blocked')]"
        )
        logging.error("Account restricted! Stopping script.")
        return True
    except:
        return False

def is_job_relevant(job):
    try:
        title = job.find_element(By.XPATH, ".//h3 | .//h2 | .//div[contains(@class, 'title')]").text.lower()
        description_elements = job.find_elements(
            By.XPATH, ".//div[contains(@class, 'description') or contains(@class, 'job-description') or contains(@class, 'summary')]"
        )
        description = description_elements[0].text.lower() if description_elements else ""
        keywords = PROFILE_DATA["skills"] + ["qa", "tester", "quality assurance", "automation"]
        logging.info(f"Job title: {title}")
        return any(keyword.lower() in title or keyword.lower() in description for keyword in keywords)
    except Exception as e:
        logging.warning(f"Error checking job relevance: {e}")
        return False

def fill_form_fields(container_xpath, max_attempts=3):
    fields_filled = False
    attempt = 0
    while attempt < max_attempts:
        try:
            form_container = driver.find_element(By.XPATH, container_xpath)
            # Text inputs
            text_inputs = form_container.find_elements(
                By.XPATH, ".//input[@type='text' or @type='tel' or @type='email' or @type='number']"
            )
            for input_field in text_inputs:
                if not input_field.is_displayed() or not input_field.is_enabled():
                    continue
                field_id = (input_field.get_attribute("id") or input_field.get_attribute("name") or "").lower()
                if "search" in field_id or field_id in filled_fields:
                    continue
                try:
                    driver.execute_script("arguments[0].scrollIntoView(true);", input_field)
                    driver.execute_script("arguments[0].value = '';", input_field)
                    time.sleep(0.3)
                    if "name" in field_id:
                        input_field.send_keys(PROFILE_DATA["name"])
                    elif "email" in field_id:
                        input_field.send_keys(PROFILE_DATA["email"])
                    elif "phone" in field_id:
                        input_field.send_keys(PROFILE_DATA["phone"])
                    elif "city" in field_id:
                        input_field.send_keys(PROFILE_DATA["city"])
                    elif "country" in field_id:
                        input_field.send_keys(PROFILE_DATA["country"])
                    elif "experience" in field_id or "summary" in field_id:
                        input_field.send_keys(PROFILE_DATA["experience"])
                    elif "skills" in field_id:
                        input_field.send_keys(", ".join(PROFILE_DATA["skills"]))
                    elif "education" in field_id:
                        input_field.send_keys(PROFILE_DATA["education"])
                    elif "title" in field_id:
                        input_field.send_keys(PROFILE_DATA["job_title"])
                    elif "certification" in field_id:
                        input_field.send_keys(PROFILE_DATA["certifications"])
                    elif "language" in field_id:
                        input_field.send_keys(PROFILE_DATA["languages"])
                    elif "numeric" in field_id and "experience" in field_id:
                        input_field.send_keys(PROFILE_DATA["numeric_years_experience"])
                    else:
                        continue
                    logging.info(f"Filled text field '{field_id}'")
                    filled_fields.add(field_id)
                    fields_filled = True
                    time.sleep(0.5)
                except ElementNotInteractableException:
                    logging.warning(f"Field '{field_id}' not interactable, skipping")
                    continue

            # Dropdowns
            dropdowns = form_container.find_elements(By.XPATH, ".//select")
            for dropdown in dropdowns:
                if not dropdown.is_displayed() or not dropdown.is_enabled():
                    continue
                field_id = (dropdown.get_attribute("id") or dropdown.get_attribute("name") or "").lower()
                if field_id in filled_fields:
                    continue
                select = Select(dropdown)
                options = [opt.text for opt in select.options]
                try:
                    if "experience" in field_id:
                        for opt in options:
                            if PROFILE_DATA["years_experience"] in opt:
                                select.select_by_visible_text(opt)
                                break
                    elif "country" in field_id:
                        for opt in options:
                            if PROFILE_DATA["country"] in opt:
                                select.select_by_visible_text(opt)
                                break
                    elif "language" in field_id:
                        for opt in options:
                            if any(lang in opt for lang in PROFILE_DATA["languages"].split(", ")):
                                select.select_by_visible_text(opt)
                                break
                    else:
                        if len(options) > 1:
                            select.select_by_index(1)
                    logging.info(f"Selected dropdown option for '{field_id}'")
                    filled_fields.add(field_id)
                    fields_filled = True
                    time.sleep(0.5)
                except ElementNotInteractableException:
                    logging.warning(f"Dropdown '{field_id}' not interactable, skipping")
                    continue

            # Checkboxes and radio buttons
            checkboxes = form_container.find_elements(By.XPATH, ".//input[@type='checkbox' or @type='radio']")
            for checkbox in checkboxes:
                if not checkbox.is_displayed() or not checkbox.is_enabled():
                    continue
                field_id = checkbox.get_attribute("id") or ""
                if field_id in filled_fields:
                    continue
                try:
                    label = driver.find_element(By.XPATH, f"//label[@for='{field_id}']").text.lower()
                    if (
                        any(skill.lower() in label for skill in PROFILE_DATA["skills"])
                        or "yes" in label
                        or "english" in label
                        or "hindi" in label
                    ):
                        if not checkbox.is_selected():
                            driver.execute_script("arguments[0].scrollIntoView(true);", checkbox)
                            checkbox.click()
                            logging.info(f"Checked '{label}'")
                            filled_fields.add(field_id)
                            fields_filled = True
                    time.sleep(0.5)
                except:
                    continue

            # File uploads
            file_inputs = form_container.find_elements(By.XPATH, ".//input[@type='file']")
            for file_input in file_inputs:
                if not file_input.is_displayed() or not file_input.is_enabled():
                    continue
                field_id = file_input.get_attribute("id") or ""
                if field_id in filled_fields:
                    continue
                try:
                    driver.execute_script("arguments[0].scrollIntoView(true);", file_input)
                    file_input.send_keys(PROFILE_DATA["resume"])
                    logging.info("Uploaded resume")
                    filled_fields.add(field_id)
                    fields_filled = True
                    time.sleep(1)
                except ElementNotInteractableException:
                    logging.warning(f"File input '{field_id}' not interactable, skipping")
                    continue

            return fields_filled
        except StaleElementReferenceException:
            attempt += 1
            logging.warning(f"Stale element in form filling, attempt {attempt}/{max_attempts}")
            time.sleep(2)
        except Exception as e:
            logging.error(f"Error filling form fields: {e}")
            return fields_filled
    return fields_filled

# === PLATFORM-SPECIFIC FUNCTIONS ===
def login_linkedin(max_attempts=3):
    attempt = 0
    while attempt < max_attempts:
        try:
            driver.get("https://www.linkedin.com/login")
            wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(EMAIL)
            driver.find_element(By.ID, "password").send_keys(PASSWORD)
            driver.find_element(By.XPATH, "//button[@type='submit']").click()
            time.sleep(5)
            if check_for_captcha():
                time.sleep(30)
            logging.info("Logged into LinkedIn")
            return True
        except (TimeoutException, ElementNotInteractableException) as e:
            attempt += 1
            logging.warning(f"Login attempt {attempt}/{max_attempts} failed for LinkedIn: {e}")
            driver.save_screenshot(f"linkedin_login_error_attempt_{attempt}.png")
            time.sleep(5)
        except Exception as e:
            logging.error(f"Error during LinkedIn login: {e}")
            driver.save_screenshot("linkedin_login_error.png")
            return False
    logging.error("Failed to log into LinkedIn after maximum attempts")
    return False

def apply_linkedin():
    driver.get("https://www.linkedin.com/jobs/search/?f_AL=true&keywords=qa%20tester")
    time.sleep(5)
    num_jobs_to_apply = 5
    for index in range(num_jobs_to_apply):
        logging.info(f"Processing LinkedIn job {index + 1}")
        filled_fields.clear()
        try:
            jobs = wait.until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, "job-card-container--clickable"))
            )
            if index >= len(jobs):
                logging.warning("No more jobs available")
                break
            job = jobs[index]
            if not is_job_relevant(job):
                logging.info("Job not relevant, skipping")
                continue
            driver.execute_script("arguments[0].scrollIntoView(true);", job)
            time.sleep(2)
            job.click()
            time.sleep(3)
            try:
                applied_label = driver.find_element(By.XPATH, "//span[contains(text(), 'Applied')]")
                logging.info("Job already applied, skipping")
                continue
            except:
                pass
            try:
                easy_apply_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(@class, 'jobs-apply-button') or contains(text(), 'Easy Apply')]")
                    )
                )
                driver.execute_script("arguments[0].scrollIntoView(true);", easy_apply_btn)
                easy_apply_btn.click()
                logging.info("Easy Apply clicked")
                time.sleep(3)
            except TimeoutException:
                logging.warning("Easy Apply button not found, skipping")
                continue
        except (StaleElementReferenceException, TimeoutException) as e:
            logging.warning(f"Error processing LinkedIn job {index + 1}: {e}")
            driver.save_screenshot(f"linkedin_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        except Exception as e:
            logging.error(f"Unexpected error processing LinkedIn job {index + 1}: {e}")
            driver.save_screenshot(f"linkedin_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        while True:
            if check_for_lock():
                break
            fields_filled = fill_form_fields("//div[contains(@class, 'jobs-easy-apply-modal')]")
            try:
                submit_btn = wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Submit application']"))
                )
                driver.execute_script("arguments[0].scrollIntoView(true);", submit_btn)
                submit_btn.click()
                logging.info("Application submitted successfully")
                time.sleep(2)
                try:
                    done_btn = wait.until(
                        EC.element_to_be_clickable((By.XPATH, "//button/span[text()='Done']/.."))
                    )
                    done_btn.click()
                    logging.info("Clicked Done on confirmation")
                except:
                    logging.info("No Done button found")
                break
            except:
                try:
                    review_btn = wait.until(
                        EC.element_to_be_clickable((By.XPATH, "//button/span[text()='Review']/.."))
                    )
                    review_btn.click()
                    logging.info("Clicked Review button")
                    time.sleep(2)
                    continue
                except:
                    try:
                        next_btn = wait.until(
                            EC.element_to_be_clickable((By.XPATH, "//button/span[text()='Next']/.."))
                        )
                        next_btn.click()
                        logging.info("Clicked Next button")
                        time.sleep(2)
                        continue
                    except:
                        try:
                            close_btn = wait.until(
                                EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Dismiss']"))
                            )
                            close_btn.click()
                            time.sleep(1)
                            discard_btn = wait.until(
                                EC.element_to_be_clickable((By.XPATH, "//button/span[text()='Discard']/.."))
                            )
                            discard_btn.click()
                            logging.info("Discarded application")
                        except:
                            logging.warning("Could not discard application")
                        break
        time.sleep(random.uniform(5, 10))

def login_naukri(max_attempts=3):
    attempt = 0
    while attempt < max_attempts:
        try:
            driver.get("https://www.naukri.com/")
            wait.until(EC.presence_of_element_located((By.ID, "usernameField"))).send_keys(EMAIL)
            driver.find_element(By.ID, "passwordField").send_keys(PASSWORD)
            driver.find_element(By.XPATH, "//button[@type='submit']").click()
            time.sleep(5)
            if check_for_captcha():
                time.sleep(30)
            logging.info("Logged into Naukri")
            return True
        except (TimeoutException, ElementNotInteractableException) as e:
            attempt += 1
            logging.warning(f"Login attempt {attempt}/{max_attempts} failed for Naukri: {e}")
            driver.save_screenshot(f"naukri_login_error_attempt_{attempt}.png")
            time.sleep(5)
        except Exception as e:
            logging.error(f"Error during Naukri login: {e}")
            driver.save_screenshot("naukri_login_error.png")
            return False
    logging.error("Failed to log into Naukri after maximum attempts")
    return False

def apply_naukri():
    driver.get("https://www.naukri.com/job-listings-qa-tester-jobs")
    time.sleep(5)
    num_jobs_to_apply = 5
    for index in range(num_jobs_to_apply):
        logging.info(f"Processing Naukri job {index + 1}")
        filled_fields.clear()
        try:
            jobs = wait.until(
                EC.presence_of_all_elements_located((By.XPATH, "//article[contains(@class, 'jobTuple')]"))
            )
            if index >= len(jobs):
                logging.warning("No more jobs available")
                break
            job = jobs[index]
            if not is_job_relevant(job):
                logging.info("Job not relevant, skipping")
                continue
            driver.execute_script("arguments[0].scrollIntoView(true);", job)
            time.sleep(2)
            job.click()
            time.sleep(3)
            apply_btn = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(), 'Apply') or contains(@class, 'apply-button')]")
                )
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", apply_btn)
            apply_btn.click()
            logging.info("Apply button clicked")
            time.sleep(3)
            if "naukri.com" not in driver.current_url:
                logging.info("External redirect, skipping")
                continue
            fill_form_fields("//div[contains(@class, 'apply-form')]")
            try:
                submit_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(text(), 'Submit') or contains(text(), 'Apply')]")
                    )
                )
                submit_btn.click()
                logging.info("Application submitted successfully")
            except:
                logging.warning("No submit button found")
        except (StaleElementReferenceException, TimeoutException) as e:
            logging.warning(f"Error processing Naukri job {index + 1}: {e}")
            driver.save_screenshot(f"naukri_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        except Exception as e:
            logging.error(f"Unexpected error processing Naukri job {index + 1}: {e}")
            driver.save_screenshot(f"naukri_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        time.sleep(random.uniform(5, 10))

def login_foundit(max_attempts=3):
    attempt = 0
    while attempt < max_attempts:
        try:
            driver.get("https://www.foundit.in/rio/login")
            wait.until(EC.presence_of_element_located((By.ID, "email"))).send_keys(EMAIL)
            driver.find_element(By.ID, "password").send_keys(PASSWORD)
            driver.find_element(By.XPATH, "//button[@type='submit']").click()
            time.sleep(5)
            if check_for_captcha():
                time.sleep(30)
            logging.info("Logged into Foundit")
            return True
        except (TimeoutException, ElementNotInteractableException) as e:
            attempt += 1
            logging.warning(f"Login attempt {attempt}/{max_attempts} failed for Foundit: {e}")
            driver.save_screenshot(f"foundit_login_error_attempt_{attempt}.png")
            time.sleep(5)
        except Exception as e:
            logging.error(f"Error during Foundit login: {e}")
            driver.save_screenshot("foundit_login_error.png")
            return False
    logging.error("Failed to log into Foundit after maximum attempts")
    return False

def apply_foundit():
    driver.get("https://www.foundit.in/job-search?search=qa+tester")
    time.sleep(5)
    num_jobs_to_apply = 5
    for index in range(num_jobs_to_apply):
        logging.info(f"Processing Foundit job {index + 1}")
        filled_fields.clear()
        try:
            jobs = wait.until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@class, 'jobTuple')]"))
            )
            if index >= len(jobs):
                logging.warning("No more jobs available")
                break
            job = jobs[index]
            if not is_job_relevant(job):
                logging.info("Job not relevant, skipping")
                continue
            driver.execute_script("arguments[0].scrollIntoView(true);", job)
            time.sleep(2)
            job.click()
            time.sleep(3)
            apply_btn = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(@class, 'apply-btn') or contains(text(), 'Apply')]")
                )
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", apply_btn)
            apply_btn.click()
            logging.info("Apply button clicked")
            time.sleep(3)
            if "foundit.in" not in driver.current_url:
                logging.info("External redirect, skipping")
                continue
            fill_form_fields("//div[contains(@class, 'apply-form')]")
            try:
                submit_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(text(), 'Submit') or contains(text(), 'Apply')]")
                    )
                )
                submit_btn.click()
                logging.info("Application submitted successfully")
            except:
                logging.warning("No submit button found")
        except (StaleElementReferenceException, TimeoutException) as e:
            logging.warning(f"Error processing Foundit job {index + 1}: {e}")
            driver.save_screenshot(f"foundit_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        except Exception as e:
            logging.error(f"Unexpected error processing Foundit job {index + 1}: {e}")
            driver.save_screenshot(f"foundit_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        time.sleep(random.uniform(5, 10))

def login_shine(max_attempts=3):
    attempt = 0
    while attempt < max_attempts:
        try:
            driver.get("https://www.shine.com/")
            wait.until(EC.presence_of_element_located((By.ID, "id_email"))).send_keys(EMAIL)
            driver.find_element(By.ID, "id_password").send_keys(PASSWORD)
            driver.find_element(By.XPATH, "//button[@type='submit']").click()
            time.sleep(5)
            if check_for_captcha():
                time.sleep(30)
            logging.info("Logged into Shine")
            return True
        except (TimeoutException, ElementNotInteractableException) as e:
            attempt += 1
            logging.warning(f"Login attempt {attempt}/{max_attempts} failed for Shine: {e}")
            driver.save_screenshot(f"shine_login_error_attempt_{attempt}.png")
            time.sleep(5)
        except Exception as e:
            logging.error(f"Error during Shine login: {e}")
            driver.save_screenshot("shine_login_error.png")
            return False
    logging.error("Failed to log into Shine after maximum attempts")
    return False

def apply_shine():
    driver.get("https://www.shine.com/job-search/qa-tester-jobs")
    time.sleep(5)
    num_jobs_to_apply = 5
    for index in range(num_jobs_to_apply):
        logging.info(f"Processing Shine job {index + 1}")
        filled_fields.clear()
        try:
            jobs = wait.until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@class, 'jobCard')]"))
            )
            if index >= len(jobs):
                logging.warning("No more jobs available")
                break
            job = jobs[index]
            if not is_job_relevant(job):
                logging.info("Job not relevant, skipping")
                continue
            driver.execute_script("arguments[0].scrollIntoView(true);", job)
            time.sleep(2)
            job.click()
            time.sleep(3)
            apply_btn = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(), 'Apply Now') or contains(@class, 'apply-btn')]")
                )
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", apply_btn)
            apply_btn.click()
            logging.info("Apply button clicked")
            time.sleep(3)
            if "shine.com" not in driver.current_url:
                logging.info("External redirect, skipping")
                continue
            fill_form_fields("//div[contains(@class, 'apply-form')]")
            try:
                submit_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(text(), 'Submit') or contains(text(), 'Apply')]")
                    )
                )
                submit_btn.click()
                logging.info("Application submitted successfully")
            except:
                logging.warning("No submit button found")
        except (StaleElementReferenceException, TimeoutException) as e:
            logging.warning(f"Error processing Shine job {index + 1}: {e}")
            driver.save_screenshot(f"shine_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        except Exception as e:
            logging.error(f"Unexpected error processing Shine job {index + 1}: {e}")
            driver.save_screenshot(f"shine_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        time.sleep(random.uniform(5, 10))

def login_indeed(max_attempts=3):
    attempt = 0
    while attempt < max_attempts:
        try:
            driver.get("https://secure.indeed.com/account/login")
            wait.until(EC.presence_of_element_located((By.ID, "email"))).send_keys(EMAIL)
            driver.find_element(By.ID, "password").send_keys(PASSWORD)
            driver.find_element(By.XPATH, "//button[@type='submit']").click()
            time.sleep(5)
            if check_for_captcha():
                time.sleep(30)
            logging.info("Logged into Indeed")
            return True
        except (TimeoutException, ElementNotInteractableException) as e:
            attempt += 1
            logging.warning(f"Login attempt {attempt}/{max_attempts} failed for Indeed: {e}")
            driver.save_screenshot(f"indeed_login_error_attempt_{attempt}.png")
            time.sleep(5)
        except Exception as e:
            logging.error(f"Error during Indeed login: {e}")
            driver.save_screenshot("indeed_login_error.png")
            return False
    logging.error("Failed to log into Indeed after maximum attempts")
    return False

def apply_indeed():
    driver.get("https://www.indeed.com/jobs?q=qa+tester")
    time.sleep(5)
    num_jobs_to_apply = 5
    for index in range(num_jobs_to_apply):
        logging.info(f"Processing Indeed job {index + 1}")
        filled_fields.clear()
        try:
            jobs = wait.until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@class, 'job_seen_beacon')]"))
            )
            if index >= len(jobs):
                logging.warning("No more jobs available")
                break
            job = jobs[index]
            if not is_job_relevant(job):
                logging.info("Job not relevant, skipping")
                continue
            driver.execute_script("arguments[0].scrollIntoView(true);", job)
            time.sleep(2)
            job.click()
            time.sleep(3)
            apply_btn = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(@class, 'job-apply-button') or contains(text(), 'Apply')]")
                )
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", apply_btn)
            apply_btn.click()
            logging.info("Apply button clicked")
            time.sleep(3)
            if "indeed.com" not in driver.current_url:
                logging.info("External redirect, skipping")
                continue
            fill_form_fields("//div[contains(@class, 'apply-form')]")
            try:
                submit_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(text(), 'Submit') or contains(text(), 'Apply')]")
                    )
                )
                submit_btn.click()
                logging.info("Application submitted successfully")
            except:
                logging.warning("No submit button found")
        except (StaleElementReferenceException, TimeoutException) as e:
            logging.warning(f"Error processing Indeed job {index + 1}: {e}")
            driver.save_screenshot(f"indeed_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        except Exception as e:
            logging.error(f"Unexpected error processing Indeed job {index + 1}: {e}")
            driver.save_screenshot(f"indeed_job_{index + 1}_error.png")
            time.sleep(2)
            continue
        time.sleep(random.uniform(5, 10))

# === MAIN EXECUTION ===
try:
    platforms = [
        ("linkedin", login_linkedin, apply_linkedin),
        ("naukri", login_naukri, apply_naukri),
        ("foundit", login_foundit, apply_foundit),
        ("shine", login_shine, apply_shine),
        ("indeed", login_indeed, apply_indeed),
    ]
    for platform_name, login_fn, apply_fn in platforms:
        logging.info(f"Starting applications for {platform_name}")
        if not initialize_driver():
            logging.error(f"Skipping {platform_name} due to WebDriver initialization failure")
            continue
        try:
            if login_fn():
                if not check_for_lock():
                    apply_fn()
            else:
                logging.error(f"Skipping {platform_name} due to login failure")
        except WebDriverException as e:
            logging.error(f"WebDriver error on {platform_name}: {e}")
            driver.save_screenshot(f"{platform_name}_error.png")
        except Exception as e:
            logging.error(f"Error on {platform_name}: {e}")
            driver.save_screenshot(f"{platform_name}_error.png")
        finally:
            try:
                driver.quit()
            except:
                pass
            logging.info(f"Driver closed for {platform_name}")
except Exception as e:
    logging.error(f"Script failed: {e}")
finally:
    try:
        driver.quit()
    except:
        pass
    logging.info("Script execution completed")