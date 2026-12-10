from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Settings:
    BASE_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent)
    FORMATTER_DATE: str = "[%(asctime)s][%(levelname)s]: %(name)s - %(message)s"

    USER_AGENT: str = "Mozilla/5.0 (compatible; mathieu-esilv-lab/1.0; educational use)"
    SITE: str = "https://www.ca-sicavetfcp.fr"
    ROBOTS_URL: str = "/robots.txt"
    TIMEOUT: int = 20
    DELAY_SECONDS: int = 3
    MAX_PAGES: int = 2

    LISTING_PATH: str = "/Particuliers/Tous-nos-placements/"
    PRODUCT_SHEET_PATH: str = "/Particuliers/product/view/{isin}"

    FDR_LOCALE: str = "fr-FR"
    FDR_COUNTRY: str = "FRA"
    FDR_PAGE_SIZE: int = 20

    SELENIUM_HEADLESS: bool = True
    SELENIUM_WINDOW_WIDTH: int = 1920
    SELENIUM_WINDOW_HEIGHT: int = 1080

    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASSWORD: str = "guest"
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_QUEUE: str = "scraping_queue"

    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB: str = "scraping"
    MONGO_COLLECTION: str = "pages"

    def __post_init__(self) -> None:
        if self.SITE and self.ROBOTS_URL == "/robots.txt":
            self.ROBOTS_URL = f"{self.SITE.rstrip('/')}/robots.txt"


settings = Settings()