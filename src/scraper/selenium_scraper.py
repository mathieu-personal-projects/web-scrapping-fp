import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from src.config import settings
from src.core.logger import getLogger
from src.core.rabbitmq import RabbitMQ


_logger = getLogger("scraper")
def _build_driver() -> webdriver.Chrome:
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
    return webdriver.Chrome(options=options)


def scrape_and_publish(rabbitmq: RabbitMQ) -> None:
    driver = _build_driver()
    try:
        _logger.info("Opening %s", settings.SITE)
        driver.get(settings.SITE)
        WebDriverWait(driver, settings.TIMEOUT).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        pages_scraped = 0
        while pages_scraped < settings.MAX_PAGES:
            current_url = driver.current_url
            _logger.info("Scraping page %d: %s", pages_scraped + 1, current_url)

            page_data = {
                "url": current_url,
                "title": driver.title,
                "content": driver.find_element(By.TAG_NAME, "body").text[:5000],
            }

            rabbitmq.publish(settings.RABBITMQ_QUEUE, json.dumps(page_data, ensure_ascii=False))
            pages_scraped += 1

            if pages_scraped < settings.MAX_PAGES:
                links = driver.find_elements(By.CSS_SELECTOR, "a[href]")
                next_url = next(
                    (
                        l.get_attribute("href")
                        for l in links
                        if l.get_attribute("href")
                        and l.get_attribute("href").startswith(settings.SITE)
                        and l.get_attribute("href") != current_url
                    ),
                    None,
                )
                if next_url is None:
                    _logger.info("No more pages stopping @ %d", pages_scraped)
                    break
                driver.get(next_url)
                WebDriverWait(driver, settings.TIMEOUT).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
                time.sleep(settings.DELAY_SECONDS)
    finally:
        driver.quit()
