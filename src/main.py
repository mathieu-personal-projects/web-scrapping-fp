import sys
import threading
from src.config import settings
from src.consumer import start_consumer
from src.core.logger import getLogger
from src.core.rabbitmq import RabbitMQ
from src.scraper.selenium_scraper import scrape_and_publish
from dataclasses import asdict


_logger = getLogger("main")
def run_producer() -> None:
    rabbitmq = RabbitMQ()
    _logger.info("RabbitMQ producer connected")
    try:
        scrape_and_publish(rabbitmq)
    finally:
        rabbitmq.close()

def _getSettings() -> None:
    for key, value in asdict(settings).items():
        _logger.info("%s = %s", key, value)

def run_consumer() -> None:
    start_consumer()

def run_pipeline() -> None:
    consumer_thread = threading.Thread(target=run_consumer, daemon=True, name="consumer")
    consumer_thread.start()
    run_producer()
    consumer_thread.join(timeout=30)
    _logger.info("Pipeline finished")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "pipeline"

    _getSettings()

    _logger.info("Starting in mode: %s", mode)
    _logger.info("Target site: %s | queue: %s | db: %s/%s",
                 settings.SITE, settings.RABBITMQ_QUEUE,
                 settings.MONGO_DB, settings.MONGO_COLLECTION)

    if mode == "producer":
        run_producer()
    elif mode == "consumer":
        run_consumer()
    else:
        run_pipeline()
