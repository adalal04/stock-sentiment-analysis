from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.db.models.daily_signal import DailySignal
from app.db.models.ticker import Ticker
from app.db.session import get_db
from app.services.analytics.leadlag import compute_leadlag

router = APIRouter(tags=["analytics"])


@router.get("/tickers/{symbol}/analytics/leadlag")
def leadlag(
    symbol: str,
    from_: date = Query(alias="from"),
    to: date = Query(),
    max_lag_days: int = Query(30, ge=1, le=120),
    db: Session = Depends(get_db),
) -> dict:
    ticker = db.scalar(select(Ticker).where(Ticker.symbol == symbol.upper()))
    if not ticker:
        return {"data": [], "meta": {"symbol": symbol.upper()}, "errors": ["ticker_not_found"]}

    rows = db.scalars(
        select(DailySignal)
        .where(and_(DailySignal.ticker_id == ticker.id, DailySignal.date >= from_, DailySignal.date <= to))
        .order_by(DailySignal.date.asc())
    ).all()

    points = [
        {
            "date": r.date,
            "return_1d": float(r.return_1d) if r.return_1d is not None else None,
            "news_count": r.news_count,
            "wiki_views": r.wiki_views,
            "spike_index": float(r.spike_index) if r.spike_index is not None else None,
        }
        for r in rows
    ]
    data = compute_leadlag(points, max_lag_days=max_lag_days)
    return {"data": data, "meta": {"symbol": ticker.symbol, "max_lag_days": max_lag_days}, "errors": []}
