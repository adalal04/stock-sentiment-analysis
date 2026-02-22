import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric, PrimaryKeyConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class DailySignal(Base):
    __tablename__ = "daily_signals"
    __table_args__ = (PrimaryKeyConstraint("ticker_id", "date", name="pk_daily_signals"),)

    ticker_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tickers.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    return_1d: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)
    news_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    wiki_views: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sec_event_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    z_news: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)
    z_wiki: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)
    spike_index: Mapped[Decimal | None] = mapped_column(Numeric(18, 8), nullable=True)
