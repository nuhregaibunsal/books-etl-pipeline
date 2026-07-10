import logging
import time
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from src.config import SCRAPER_CONFIG

logger = logging.getLogger(__name__)

RATING_WORDS = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def _build_robot_parser(base_url: str) -> RobotFileParser:
    parser = RobotFileParser()
    parser.set_url(urljoin(base_url, "/robots.txt"))
    try:
        parser.read()
    except Exception as error:
        logger.warning("Could not read robots.txt: %s", error)
    return parser


def _is_allowed(parser: RobotFileParser, url: str, user_agent: str) -> bool:
    try:
        return parser.can_fetch(user_agent, url)
    except Exception:
        return True


def _parse_rating(article) -> int:
    tag = article.select_one("p.star-rating")
    if tag is None:
        return 0
    for css_class in tag.get("class", []):
        if css_class in RATING_WORDS:
            return RATING_WORDS[css_class]
    return 0


def _parse_book(article, page_url: str) -> dict:
    title_tag = article.select_one("h3 a")
    price_tag = article.select_one("p.price_color")
    stock_tag = article.select_one("p.instock.availability")
    link = title_tag.get("href") if title_tag else None

    return {
        "title": title_tag.get("title").strip() if title_tag else None,
        "price_raw": price_tag.get_text(strip=True) if price_tag else None,
        "availability_raw": stock_tag.get_text(strip=True) if stock_tag else None,
        "rating": _parse_rating(article),
        "product_url": urljoin(page_url, link) if link else None,
    }


def _page_url(base_url: str, page_number: int) -> str:
    if page_number == 1:
        return urljoin(base_url + "/", "catalogue/page-1.html")
    return urljoin(base_url + "/", f"catalogue/page-{page_number}.html")


def scrape() -> list[dict]:
    config = SCRAPER_CONFIG
    session = requests.Session()
    session.headers.update({"User-Agent": config.user_agent})

    robot_parser = _build_robot_parser(config.base_url)
    records: list[dict] = []

    for page_number in range(1, config.max_pages + 1):
        url = _page_url(config.base_url, page_number)

        if not _is_allowed(robot_parser, url, config.user_agent):
            logger.warning("Skipping disallowed URL by robots.txt: %s", url)
            continue

        logger.info("Fetching page %s: %s", page_number, url)
        response = session.get(url, timeout=15)

        if response.status_code == 404:
            logger.info("No more pages after page %s", page_number - 1)
            break

        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.select("article.product_pod")

        if not articles:
            logger.info("No products found on page %s", page_number)
            break

        for article in articles:
            records.append(_parse_book(article, url))

        time.sleep(config.request_delay)

    logger.info("Extraction complete: %s raw records scraped", len(records))
    return records
