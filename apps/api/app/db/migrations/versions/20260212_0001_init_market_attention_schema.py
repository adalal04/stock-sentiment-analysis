"""init market attention schema

Revision ID: 20260212_0001
Revises:
Create Date: 2026-02-12 00:00:00

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260212_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tickers",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("symbol", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("cik", sa.String(length=10), nullable=True),
        sa.Column("wiki_title", sa.String(length=255), nullable=True),
        sa.Column("gdelt_query", sa.String(length=2048), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tickers_symbol", "tickers", ["symbol"], unique=True)

    op.create_table(
        "price_bars",
        sa.Column("ticker_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("open", sa.Numeric(18, 6), nullable=False),
        sa.Column("high", sa.Numeric(18, 6), nullable=False),
        sa.Column("low", sa.Numeric(18, 6), nullable=False),
        sa.Column("close", sa.Numeric(18, 6), nullable=False),
        sa.Column("volume", sa.BigInteger(), nullable=True),
        sa.Column("source", sa.String(length=32), nullable=False, server_default="stooq"),
        sa.ForeignKeyConstraint(["ticker_id"], ["tickers.id"]),
        sa.PrimaryKeyConstraint("ticker_id", "date", name="pk_price_bars"),
    )

    op.create_table(
        "news_agg",
        sa.Column("ticker_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("article_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("norm_count", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["ticker_id"], ["tickers.id"]),
        sa.PrimaryKeyConstraint("ticker_id", "date", name="pk_news_agg"),
    )

    op.create_table(
        "news_articles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("ticker_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("source_domain", sa.String(length=255), nullable=True),
        sa.Column("language", sa.String(length=16), nullable=True),
        sa.Column("raw_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("ingested_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["ticker_id"], ["tickers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("url"),
    )
    op.create_index("ix_news_articles_published_at", "news_articles", ["published_at"], unique=False)

    op.create_table(
        "wiki_pageviews",
        sa.Column("ticker_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("views", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("project", sa.String(length=64), nullable=False, server_default="en.wikipedia.org"),
        sa.ForeignKeyConstraint(["ticker_id"], ["tickers.id"]),
        sa.PrimaryKeyConstraint("ticker_id", "date", name="pk_wiki_pageviews"),
    )

    op.create_table(
        "sec_filings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("ticker_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("filed_at", sa.Date(), nullable=False),
        sa.Column("form_type", sa.String(length=32), nullable=False),
        sa.Column("accession_number", sa.String(length=32), nullable=False),
        sa.Column("filing_url", sa.Text(), nullable=False),
        sa.Column("primary_doc_url", sa.Text(), nullable=True),
        sa.Column("raw_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(["ticker_id"], ["tickers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ticker_id", "accession_number", name="uq_sec_ticker_accession"),
    )
    op.create_index("ix_sec_filings_filed_at", "sec_filings", ["filed_at"], unique=False)
    op.create_index("ix_sec_filings_form_type", "sec_filings", ["form_type"], unique=False)

    op.create_table(
        "daily_signals",
        sa.Column("ticker_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("return_1d", sa.Numeric(18, 8), nullable=True),
        sa.Column("news_count", sa.Integer(), nullable=True),
        sa.Column("wiki_views", sa.Integer(), nullable=True),
        sa.Column("sec_event_count", sa.Integer(), nullable=True),
        sa.Column("z_news", sa.Numeric(18, 8), nullable=True),
        sa.Column("z_wiki", sa.Numeric(18, 8), nullable=True),
        sa.Column("spike_index", sa.Numeric(18, 8), nullable=True),
        sa.ForeignKeyConstraint(["ticker_id"], ["tickers.id"]),
        sa.PrimaryKeyConstraint("ticker_id", "date", name="pk_daily_signals"),
    )


def downgrade() -> None:
    op.drop_table("daily_signals")

    op.drop_index("ix_sec_filings_form_type", table_name="sec_filings")
    op.drop_index("ix_sec_filings_filed_at", table_name="sec_filings")
    op.drop_table("sec_filings")

    op.drop_table("wiki_pageviews")

    op.drop_index("ix_news_articles_published_at", table_name="news_articles")
    op.drop_table("news_articles")

    op.drop_table("news_agg")
    op.drop_table("price_bars")

    op.drop_index("ix_tickers_symbol", table_name="tickers")
    op.drop_table("tickers")
