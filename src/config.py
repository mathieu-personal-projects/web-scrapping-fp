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

    def __post_init__(self) -> None:
        if self.SITE and self.ROBOTS_URL == "/robots.txt":
            self.ROBOTS_URL = f"{self.SITE.rstrip('/')}/robots.txt"


settings = Settings()