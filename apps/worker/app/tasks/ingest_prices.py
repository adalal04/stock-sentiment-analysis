from datetime import timedelta

from celery.utils.log import get_task_logger
from sqlalchemy import text

from app.celery_app import celery
from app.clients import stooq_daily
from app.db import SessionLocal
from app.settings import settings

logger = get_task_logger(__name__)


@celery.task
def ingest_prices(symbol: str, start_date: str, end_date: str) -> dict:
    from datetime import date

    s = date.fromisoformat(start_date)
    e = date.fromisoformat(end_date)
    db = SessionLocal()
    try:
        ticker = db.execute(text("SELECT id, symbol FROM tickers WHERE symbol = :symbol"), {"symbol": symbol.upper()}).mappings().first()
        if not ticker:
            return {"status": "skip", "reason": "ticker_not_found", "symbol": symbol.upper()}

        rows = stooq_daily(symbol.upper(), s, e)
        for r in rows:
            db.execute(
                text(
                    """
                    INSERT INTO price_bars (ticker_id, date, open, high, low, close, volume, source)
                    VALUES (:ticker_id, :date, :open, :high, :low, :close, :volume, 'stooq')
                    ON CONFLICT (ticker_id, date)
                    DO UPDATE SET open=:open, high=:high, low=:low, close=:close, volume=:volume
                    """
                ),
                {"ticker_id": ticker["id"], **r},
            )
        db.commit()
        return {"status": "ok", "symbol": symbol.upper(), "bars_ingested": len(rows)}
    finally:
        db.close()


@celery.task
def ingest_prices_all() -> dict:
    from datetime import datetime

    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=settings.default_lookback_days)
    db = SessionLocal()
    try:
        symbols = [r[0] for r in db.execute(text("SELECT symbol FROM tickers WHERE active = TRUE")).all()]
    finally:
        db.close()

    total = 0
    for symbol in symbols:
        res = ingest_prices(symbol, start_date.isoformat(), end_date.isoformat())
        total += int(res.get("bars_ingested", 0))
    logger.info("ingest_prices_all complete", extra={"symbols": len(symbols), "bars": total})
    return {"status": "ok", "symbols": len(symbols), "bars_ingested": total}
