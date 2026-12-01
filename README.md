# Web Scraping & ETL Pipeline

[![CI](https://github.com/nuhregaibunsal/books-etl-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/nuhregaibunsal/books-etl-pipeline/actions/workflows/ci.yml)

A standalone, end-to-end **ETL (Extract, Transform, Load)** pipeline built natively in Python.
It scrapes book data from [books.toscrape.com](https://books.toscrape.com), cleans and
normalizes it with **pandas**, and loads it idempotently into a **PostgreSQL** database
running inside a **Docker** container.

## Architecture

```mermaid
flowchart TD
    W["books.toscrape.com"] -->|requests + BeautifulSoup| E["Extract<br/>raw records"]
    E -->|pandas| T["Transform<br/>clean DataFrame"]
    T -->|SQLAlchemy + psycopg2| L[("PostgreSQL (Docker)<br/>idempotent upsert")]
```

| Stage | Module | Responsibility |
|-------|--------|----------------|
| Extract | `src/extract.py` | Fetch pages, respect `robots.txt`, rate-limit, parse fields |
| Transform | `src/transform.py` | Parse prices/stock, cast types, drop nulls, stamp timestamp |
| Load | `src/load.py`, `src/schema.py` | Ensure schema, idempotent `ON CONFLICT` upsert |
| Orchestration | `src/pipeline.py`, `main.py` | Wire stages together, emit execution summary |

### Extracted fields

`title`, `price`, `rating` (1–5), `in_stock`, `stock_count`, `product_url`, `scraped_at`.

## Prerequisites

- Python 3.10+
- Docker & Docker Compose

## Setup

```bash
cp .env.example .env

docker compose up -d

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

Example output:

```
2026-07-10 09:00:00 | INFO    | src.extract  | Extraction complete: 60 raw records scraped
2026-07-10 09:00:01 | INFO    | src.transform| Transformation complete: 60 clean rows produced
2026-07-10 09:00:02 | INFO    | src.load     | Load complete: 60 rows upserted into 'books'
2026-07-10 09:00:02 | INFO    | main         | ====================================================
2026-07-10 09:00:02 | INFO    | main         | ETL PIPELINE SUMMARY
2026-07-10 09:00:02 | INFO    | main         | Rows scraped      : 60
2026-07-10 09:00:02 | INFO    | main         | Rows transformed  : 60
2026-07-10 09:00:02 | INFO    | main         | Rows upserted     : 60
2026-07-10 09:00:02 | INFO    | main         | Total rows in DB  : 60
2026-07-10 09:00:02 | INFO    | main         | ====================================================
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover the transform step with fixed in-memory records: price and stock parsing,
type casting, dropping null rows, de-duplication by URL and the timestamp stamp. No database
or network is needed.

## Idempotency

`product_url` carries a `UNIQUE` constraint. Loading uses PostgreSQL's
`INSERT ... ON CONFLICT (product_url) DO UPDATE`, so re-running the pipeline
**updates existing rows** (refreshing price, stock, rating and `updated_at`) instead of
creating duplicates. Row counts stay stable across repeated runs.

## Configuration

All settings come from environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_DB` | `etl_db` | Database name |
| `POSTGRES_USER` | `etl_user` | Database user |
| `POSTGRES_PASSWORD` | `etl_password` | Database password |
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Exposed database port |
| `SCRAPE_BASE_URL` | `https://books.toscrape.com` | Scrape target |
| `SCRAPE_MAX_PAGES` | `3` | Catalogue pages to fetch |
| `SCRAPE_REQUEST_DELAY` | `1.0` | Delay (seconds) between requests |

## Theoretical Background

**Web Scraping & ethics.** Web scraping is the automated extraction of data from websites
by parsing their HTML. Before scraping, a developer must check the site's `robots.txt` to
respect disallowed paths, apply rate limiting so the server is not overloaded, review the
site's Terms of Service, and avoid collecting personal or copyrighted data.

**ETL & the Transform layer.** ETL stands for Extract, Transform, Load. The Transform layer
is critical because raw web data is messy — prices arrive as strings like `"£24.99"`,
values may be missing, and types are inconsistent — so it must be cleaned, parsed, and
typed correctly before it can be safely stored and queried in a relational database.

**PostgreSQL in Docker.** Running databases in Docker gives isolated, reproducible
environments that match across machines, keeps the host clean, allows quick teardown and
recreation, and makes it trivial to pin a specific engine version for the project.

## Project Structure

```
.
├── main.py
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── tests/
│   └── test_transform.py
├── .env.example
├── sql/
│   └── schema.sql
└── src/
    ├── config.py
    ├── extract.py
    ├── transform.py
    ├── schema.py
    ├── load.py
    └── pipeline.py
```
