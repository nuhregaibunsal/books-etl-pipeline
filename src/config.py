import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _get_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, default))
    except (TypeError, ValueError):
        return default


def _get_float(key: str, default: float) -> float:
    try:
        return float(os.getenv(key, default))
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class DatabaseConfig:
    db: str = os.getenv("POSTGRES_DB", "etl_db")
    user: str = os.getenv("POSTGRES_USER", "etl_user")
    password: str = os.getenv("POSTGRES_PASSWORD", "etl_password")
    host: str = os.getenv("POSTGRES_HOST", "localhost")
    port: int = _get_int("POSTGRES_PORT", 5432)

    @property
    def url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.db}"
        )


@dataclass(frozen=True)
class ScraperConfig:
    base_url: str = os.getenv("SCRAPE_BASE_URL", "https://books.toscrape.com")
    max_pages: int = _get_int("SCRAPE_MAX_PAGES", 3)
    request_delay: float = _get_float("SCRAPE_REQUEST_DELAY", 1.0)
    user_agent: str = "i2i-Academy-ETL-Bot/1.0 (+educational-purpose)"


DB_CONFIG = DatabaseConfig()
SCRAPER_CONFIG = ScraperConfig()
