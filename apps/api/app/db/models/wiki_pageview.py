import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, PrimaryKeyConstraint, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class WikiPageview(Base):
    __tablename__ = "wiki_pageviews"
    __table_args__ = (PrimaryKeyConstraint("ticker_id", "date", name="pk_wiki_pageviews"),)

    ticker_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tickers.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    views: Mapped[int] = mapped_column(Integer, default=0)
    project: Mapped[str] = mapped_column(String(64), default="en.wikipedia.org")
