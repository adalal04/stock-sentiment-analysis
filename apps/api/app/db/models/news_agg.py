import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, PrimaryKeyConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class NewsAgg(Base):
    __tablename__ = "news_agg"
    __table_args__ = (PrimaryKeyConstraint("ticker_id", "date", name="pk_news_agg"),)

    ticker_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tickers.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    article_count: Mapped[int] = mapped_column(Integer, default=0)
    norm_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
