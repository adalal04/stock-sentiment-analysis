from datetime import datetime, timedelta

from celery.utils.log import get_task_logger
from sqlalchemy import text

from app.celery_app import celery
from app.clients import wiki_daily
from app.db import SessionLocal
from app.settings import settings

logger = get_task_logger(__name__)


@celery.task
def ingest_wiki(symbol: str, start_date: str, end_date: str) -> dict:
    from datetime import date

    s = date.fromisoformat(start_date)
    e = date.fromisoformat(end_date)

    db = SessionLocal()
    try:
        ticker = db.execute(
            text("SELECT id, wiki_title FROM tickers WHERE symbol = :symbol"),
            {"symbol": symbol.upper()},
        ).mappings().first()
        if not ticker or not ticker["wiki_title"]:
            return {"status": "skip", "reason": "missing_wiki_title", "symbol": symbol.upper()}

        rows = wiki_daily(ticker["wiki_title"], s, e)
        for r in rows:
            db.execute(
                text(
                    """
                    INSERT INTO wiki_pageviews (ticker_id, date, views, project)
                    VALUES (:ticker_id, :date, :views, 'en.wikipedia.org')
                    ON CONFLICT (ticker_id, date)
                    DO UPDATE SET views=:views
                    """
                ),
                {"ticker_id": ticker["id"], **r},
            )
        db.commit()
        return {"status": "ok", "symbol": symbol.upper(), "rows_upserted": len(rows)}
    finally:
        db.close()


@celery.task
def ingest_wiki_all() -> dict:
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=settings.default_lookback_days)

    db = SessionLocal()
    try:
        symbols = [r[0] for r in db.execute(text("SELECT symbol FROM tickers WHERE active = TRUE")).all()]
    finally:
        db.close()

    total = 0
    failures = 0
    for symbol in symbols:
        try:
            res = ingest_wiki(symbol, start_date.isoformat(), end_date.isoformat())
            total += int(res.get("rows_upserted", 0))
        except Exception as exc:
            failures += 1
            logger.warning("ingest_wiki failed for symbol", extra={"symbol": symbol, "error": str(exc)})
    logger.info("ingest_wiki_all complete", extra={"symbols": len(symbols), "rows": total, "failures": failures})
    return {"status": "ok", "symbols": len(symbols), "rows_upserted": total, "failures": failures}
