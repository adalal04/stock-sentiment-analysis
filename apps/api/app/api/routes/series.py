from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.db.models.daily_signal import DailySignal
from app.db.models.news_agg import NewsAgg
from app.db.models.price_bar import PriceBar
from app.db.models.sec_filing import SecFiling
from app.db.models.ticker import Ticker
from app.db.models.wiki_pageview import WikiPageview
from app.db.session import get_db

router = APIRouter(tags=["series"])


@router.get("/tickers/{symbol}/series")
def get_series(symbol: str, from_: date = Query(alias="from"), to: date = Query(), db: Session = Depends(get_db)) -> dict:
    ticker = db.scalar(select(Ticker).where(Ticker.symbol == symbol.upper()))
    if not ticker:
        return {"data": None, "meta": {"symbol": symbol.upper()}, "errors": ["ticker_not_found"]}

    prices = db.scalars(
        select(PriceBar)
        .where(and_(PriceBar.ticker_id == ticker.id, PriceBar.date >= from_, PriceBar.date <= to))
        .order_by(PriceBar.date.asc())
    ).all()
    news = db.scalars(
        select(NewsAgg)
        .where(and_(NewsAgg.ticker_id == ticker.id, NewsAgg.date >= from_, NewsAgg.date <= to))
        .order_by(NewsAgg.date.asc())
    ).all()
    wiki = db.scalars(
        select(WikiPageview)
        .where(and_(WikiPageview.ticker_id == ticker.id, WikiPageview.date >= from_, WikiPageview.date <= to))
        .order_by(WikiPageview.date.asc())
    ).all()
    sec_counts = db.execute(
        select(SecFiling.filed_at, func.count(SecFiling.id).label("count"))
        .where(and_(SecFiling.ticker_id == ticker.id, SecFiling.filed_at >= from_, SecFiling.filed_at <= to))
        .group_by(SecFiling.filed_at)
        .order_by(SecFiling.filed_at.asc())
    ).all()
    signals = db.scalars(
        select(DailySignal)
        .where(and_(DailySignal.ticker_id == ticker.id, DailySignal.date >= from_, DailySignal.date <= to))
        .order_by(DailySignal.date.asc())
    ).all()

    data = {
        "symbol": ticker.symbol,
        "from": str(from_),
        "to": str(to),
        "prices": [
            {
                "date": p.date.isoformat(),
                "open": float(p.open),
                "high": float(p.high),
                "low": float(p.low),
                "close": float(p.close),
                "volume": p.volume,
            }
            for p in prices
        ],
        "news": [{"date": n.date.isoformat(), "article_count": n.article_count, "norm_count": n.norm_count} for n in news],
        "wiki": [{"date": w.date.isoformat(), "views": w.views} for w in wiki],
        "sec": [{"date": s.filed_at.isoformat(), "count": int(s.count)} for s in sec_counts],
        "signals": [
            {
                "date": s.date.isoformat(),
                "return_1d": float(s.return_1d) if s.return_1d is not None else None,
                "news_count": s.news_count,
                "wiki_views": s.wiki_views,
                "sec_event_count": s.sec_event_count,
                "z_news": float(s.z_news) if s.z_news is not None else None,
                "z_wiki": float(s.z_wiki) if s.z_wiki is not None else None,
                "spike_index": float(s.spike_index) if s.spike_index is not None else None,
            }
            for s in signals
        ],
    }
    return {"data": data, "meta": {"symbol": ticker.symbol}, "errors": []}
