from datetime import timezone

import pandas as pd
import pytest

from src.transform import _parse_price, _parse_stock_count, transform

COLUMNS = [
    "title",
    "price",
    "rating",
    "in_stock",
    "stock_count",
    "product_url",
    "scraped_at",
]


def record(**overrides) -> dict:
    base = {
        "title": "A Light in the Attic",
        "price_raw": "£51.77",
        "rating": 3,
        "availability_raw": "In stock (22 available)",
        "product_url": "https://books.toscrape.com/a-light/index.html",
    }
    base.update(overrides)
    return base


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("£51.77", 51.77),
        ("Â£51.77", 51.77),
        ("£1,234.50", 1234.5),
        ("£10", 10.0),
        ("£0.99", 0.99),
        ("£12.345", 12.35),
    ],
)
def test_parse_price_valid(raw, expected):
    assert _parse_price(raw) == expected


@pytest.mark.parametrize("raw", [None, "", "free", "£"])
def test_parse_price_missing_or_unparseable(raw):
    assert _parse_price(raw) is None


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("In stock (22 available)", 22),
        ("In stock (1 available)", 1),
        ("In stock", 1),
        ("in stock", 1),
        ("Out of stock", 0),
        ("", 0),
        (None, 0),
    ],
)
def test_parse_stock_count(raw, expected):
    assert _parse_stock_count(raw) == expected


def test_transform_empty_input_returns_typed_empty_frame():
    df = transform([])
    assert list(df.columns) == COLUMNS
    assert df.empty


def test_transform_output_columns_and_types():
    df = transform([record()])
    assert list(df.columns) == COLUMNS
    row = df.iloc[0]
    assert row["title"] == "A Light in the Attic"
    assert row["price"] == 51.77
    assert row["rating"] == 3
    assert row["stock_count"] == 22
    assert bool(row["in_stock"]) is True
    assert pd.api.types.is_integer_dtype(df["rating"])
    assert pd.api.types.is_integer_dtype(df["stock_count"])
    assert pd.api.types.is_float_dtype(df["price"])
    assert pd.api.types.is_bool_dtype(df["in_stock"])


def test_transform_casts_string_rating_and_defaults_bad_rating_to_zero():
    df = transform(
        [
            record(rating="4", product_url="https://x/1"),
            record(rating="not a number", product_url="https://x/2"),
            record(rating=None, product_url="https://x/3"),
        ]
    )
    assert df["rating"].tolist() == [4, 0, 0]


def test_transform_out_of_stock_row():
    df = transform([record(availability_raw="Out of stock")])
    assert df.iloc[0]["stock_count"] == 0
    assert bool(df.iloc[0]["in_stock"]) is False


def test_transform_missing_price_becomes_zero():
    df = transform([record(price_raw=None)])
    assert df.iloc[0]["price"] == 0.0


def test_transform_strips_title_whitespace():
    df = transform([record(title="  Sapiens  \n")])
    assert df.iloc[0]["title"] == "Sapiens"


def test_transform_drops_rows_with_null_title_or_url():
    df = transform(
        [
            record(title=None, product_url="https://x/1"),
            record(product_url=None),
            record(title="Kept", product_url="https://x/3"),
        ]
    )
    assert df["title"].tolist() == ["Kept"]


def test_transform_deduplicates_by_url_keeping_last():
    df = transform(
        [
            record(price_raw="£10.00", product_url="https://x/dup"),
            record(price_raw="£12.00", product_url="https://x/dup"),
            record(product_url="https://x/other"),
        ]
    )
    assert len(df) == 2
    dup = df[df["product_url"] == "https://x/dup"].iloc[0]
    assert dup["price"] == 12.0


def test_transform_stamps_utc_timestamp():
    df = transform([record(product_url="https://x/1"), record(product_url="https://x/2")])
    stamps = df["scraped_at"]
    assert stamps.nunique() == 1
    assert stamps.iloc[0].tzinfo is not None
    assert stamps.iloc[0].utcoffset() == timezone.utc.utcoffset(None)


def test_transform_does_not_mutate_input_records():
    records = [record()]
    snapshot = [dict(r) for r in records]
    transform(records)
    assert records == snapshot
