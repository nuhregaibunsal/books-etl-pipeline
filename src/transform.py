import logging
import re
from datetime import datetime, timezone

import pandas as pd

logger = logging.getLogger(__name__)

PRICE_PATTERN = re.compile(r"[-+]?\d*\.?\d+")
STOCK_PATTERN = re.compile(r"\((\d+)\s+available\)")


def _parse_price(raw: str | None) -> float | None:
    if not raw:
        return None
    match = PRICE_PATTERN.search(raw.replace(",", ""))
    if not match:
        return None
    return round(float(match.group()), 2)


def _parse_stock_count(raw: str | None) -> int:
    if not raw:
        return 0
    match = STOCK_PATTERN.search(raw)
    if match:
        return int(match.group(1))
    return 1 if "in stock" in raw.lower() else 0


def transform(records: list[dict]) -> pd.DataFrame:
    if not records:
        logger.warning("No records to transform")
        return pd.DataFrame(
            columns=[
                "title",
                "price",
                "rating",
                "in_stock",
                "stock_count",
                "product_url",
                "scraped_at",
            ]
        )

    df = pd.DataFrame(records)

    df["price"] = df["price_raw"].apply(_parse_price)
    df["stock_count"] = df["availability_raw"].apply(_parse_stock_count)
    df["in_stock"] = df["stock_count"] > 0
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0).astype(int)

    df["title"] = df["title"].astype("string").str.strip()
    df = df.dropna(subset=["title", "product_url"])
    df = df.drop_duplicates(subset=["product_url"], keep="last")

    df["price"] = df["price"].fillna(0.0)
    df["scraped_at"] = datetime.now(timezone.utc)

    result = df[
        [
            "title",
            "price",
            "rating",
            "in_stock",
            "stock_count",
            "product_url",
            "scraped_at",
        ]
    ].reset_index(drop=True)

    logger.info("Transformation complete: %s clean rows produced", len(result))
    return result
