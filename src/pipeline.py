import logging
from dataclasses import dataclass

from src.extract import scrape
from src.load import count_rows, create_engine_from_config, ensure_schema, load
from src.transform import transform

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    scraped: int
    transformed: int
    loaded: int
    total_in_db: int


def run_pipeline() -> PipelineResult:
    raw_records = scrape()
    scraped_count = len(raw_records)

    clean_df = transform(raw_records)
    transformed_count = len(clean_df)

    engine = create_engine_from_config()
    ensure_schema(engine)
    loaded_count = load(engine, clean_df)
    total = count_rows(engine)
    engine.dispose()

    return PipelineResult(
        scraped=scraped_count,
        transformed=transformed_count,
        loaded=loaded_count,
        total_in_db=total,
    )
