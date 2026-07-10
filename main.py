import logging
import sys

from src.pipeline import run_pipeline


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def main() -> int:
    configure_logging()
    logger = logging.getLogger("main")

    try:
        result = run_pipeline()
    except Exception as error:
        logger.exception("Pipeline failed: %s", error)
        return 1

    logger.info("=" * 52)
    logger.info("ETL PIPELINE SUMMARY")
    logger.info("Rows scraped      : %s", result.scraped)
    logger.info("Rows transformed  : %s", result.transformed)
    logger.info("Rows upserted     : %s", result.loaded)
    logger.info("Total rows in DB  : %s", result.total_in_db)
    logger.info("=" * 52)
    return 0


if __name__ == "__main__":
    sys.exit(main())
