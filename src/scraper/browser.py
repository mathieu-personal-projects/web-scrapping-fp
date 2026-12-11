import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from src.config import settings


def build_driver() -> webdriver.Chrome:
    options = Options()
    if settings.SELENIUM_HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument(
        f"--window-size={settings.SELENIUM_WINDOW_WIDTH},{settings.SELENIUM_WINDOW_HEIGHT}"
    )
    options.add_argument(f"--user-agent={settings.USER_AGENT}")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    chromium_path = os.environ.get("CHROME_BIN", "/usr/bin/chromium")
    if os.path.exists(chromium_path):
        options.binary_location = chromium_path
    return webdriver.Chrome(options=options)
