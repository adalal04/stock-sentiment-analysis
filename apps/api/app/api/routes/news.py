from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.db.models.news_article import NewsArticle
from app.db.models.ticker import Ticker
from app.db.session import get_db

router = APIRouter(tags=["news"])


@router.get("/tickers/{symbol}/news")
def get_news_for_day(symbol: str, date_: date = Query(alias="date"), limit: int = Query(200, le=500), db: Session = Depends(get_db)) -> dict:
    ticker = db.scalar(select(Ticker).where(Ticker.symbol == symbol.upper()))
    if not ticker:
        return {"data": [], "meta": {"symbol": symbol.upper()}, "errors": ["ticker_not_found"]}

    start_dt = datetime.combine(date_, time.min, tzinfo=timezone.utc)
    end_dt = start_dt + timedelta(days=1)

    rows = db.scalars(
        select(NewsArticle)
        .where(and_(NewsArticle.ticker_id == ticker.id, NewsArticle.published_at >= start_dt, NewsArticle.published_at < end_dt))
        .order_by(NewsArticle.published_at.desc())
        .limit(limit)
    ).all()

    data = [
        {
            "title": r.title,
            "url": r.url,
            "published_at": r.published_at.isoformat(),
            "source_domain": r.source_domain,
            "language": r.language,
        }
        for r in rows
    ]
    return {"data": data, "meta": {"symbol": ticker.symbol, "date": str(date_), "count": len(data)}, "errors": []}
