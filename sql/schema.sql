CREATE TABLE IF NOT EXISTS books (
    id           SERIAL PRIMARY KEY,
    title        TEXT        NOT NULL,
    price        NUMERIC(10, 2) NOT NULL DEFAULT 0,
    rating       SMALLINT    NOT NULL DEFAULT 0,
    in_stock     BOOLEAN     NOT NULL DEFAULT FALSE,
    stock_count  INTEGER     NOT NULL DEFAULT 0,
    product_url  TEXT        NOT NULL UNIQUE,
    scraped_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_books_rating ON books (rating);
CREATE INDEX IF NOT EXISTS idx_books_price ON books (price);
