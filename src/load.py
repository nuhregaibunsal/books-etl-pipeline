import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Engine

from src.config import DB_CONFIG
from src.schema import books_table, metadata

logger = logging.getLogger(__name__)

SCHEMA_FILE = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"


def create_engine_from_config() -> Engine:
    return create_engine(DB_CONFIG.url, pool_pre_ping=True, future=True)


def ensure_schema(engine: Engine) -> None:
    metadata.create_all(engine)
    logger.info("Schema ensured (table 'books' ready)")


def load(engine: Engine, df: pd.DataFrame) -> int:
    if df.empty:
        logger.warning("No rows to load")
        return 0

    rows = df.to_dict(orient="records")
    statement = insert(books_table).values(rows)
    upsert = statement.on_conflict_do_update(
        index_elements=["product_url"],
        set_={
            "title": statement.excluded.title,
            "price": statement.excluded.price,
            "rating": statement.excluded.rating,
            "in_stock": statement.excluded.in_stock,
            "stock_count": statement.excluded.stock_count,
            "scraped_at": statement.excluded.scraped_at,
            "updated_at": text("NOW()"),
        },
    )

    with engine.begin() as connection:
        result = connection.execute(upsert)

    affected = result.rowcount if result.rowcount is not None else len(rows)
    logger.info("Load complete: %s rows upserted into 'books'", affected)
    return affected


def count_rows(engine: Engine) -> int:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT COUNT(*) FROM books"))
        return int(result.scalar_one())
