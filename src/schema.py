from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    MetaData,
    Numeric,
    SmallInteger,
    Table,
    Text,
    func,
)

metadata = MetaData()

books_table = Table(
    "books",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("title", Text, nullable=False),
    Column("price", Numeric(10, 2), nullable=False, server_default="0"),
    Column("rating", SmallInteger, nullable=False, server_default="0"),
    Column("in_stock", Boolean, nullable=False, server_default="false"),
    Column("stock_count", Integer, nullable=False, server_default="0"),
    Column("product_url", Text, nullable=False, unique=True),
    Column("scraped_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("updated_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)
