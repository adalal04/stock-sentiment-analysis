from datetime import datetime, timedelta

from celery.utils.log import get_task_logger
from sqlalchemy import text

from app.celery_app import celery
from app.clients import gdelt_artlist, gdelt_timeline
from app.db import SessionLocal
from app.settings import settings

logger = get_task_logger(__name__)


@celery.task
def ingest_gdelt(symbol: str, start_date: str, end_date: str) -> dict:
    from datetime import date

    s = date.fromisoformat(start_date)
    e = date.fromisoformat(end_date)

    db = SessionLocal()
    try:
        ticker = db.execute(
            text("SELECT id, gdelt_query FROM tickers WHERE symbol = :symbol"),
            {"symbol": symbol.upper()},
        ).mappings().first()
        if not ticker:
            return {"status": "skip", "reason": "ticker_not_found", "symbol": symbol.upper()}

        timeline = gdelt_timeline(ticker["gdelt_query"], s, e)
        for row in timeline:
            db.execute(
                text(
                    """
                    INSERT INTO news_agg (ticker_id, date, article_count, norm_count)
                    VALUES (:ticker_id, :date, :article_count, :norm_count)
                    ON CONFLICT (ticker_id, date)
                    DO UPDATE SET article_count=:article_count, norm_count=:norm_count
                    """
                ),
                {"ticker_id": ticker["id"], **row},
            )

        recent_start = max(s, e - timedelta(days=14))
        try:
            articles = gdelt_artlist(ticker["gdelt_query"], recent_start, e)
        except Exception as exc:
            logger.warning(
                "gdelt artlist fetch failed, keeping timeline counts",
                extra={"symbol": symbol.upper(), "error": str(exc)},
            )
            articles = []
        for article in articles:
            if article["published_at"] is None:
                continue
            db.execute(
                text(
                    """
                    INSERT INTO news_articles (id, ticker_id, published_at, title, url, source_domain, language, raw_json)
                    VALUES (gen_random_uuid(), :ticker_id, :published_at, :title, :url, :source_domain, :language, CAST(:raw_json AS jsonb))
                    ON CONFLICT (url)
                    DO UPDATE SET title=:title, source_domain=:source_domain, language=:language, raw_json=CAST(:raw_json AS jsonb)
                    """
                ),
                {
                    "ticker_id": ticker["id"],
                    "published_at": article["published_at"],
                    "title": article["title"],
                    "url": article["url"],
                    "source_domain": article["source_domain"],
                    "language": article["language"],
                    "raw_json": __import__("json").dumps(article["raw_json"]),
                },
            )

        db.commit()
        return {"status": "ok", "symbol": symbol.upper(), "days_upserted": len(timeline), "articles_upserted": len(articles)}
    finally:
        db.close()


@celery.task
def ingest_gdelt_all() -> dict:
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=settings.default_lookback_days)

    db = SessionLocal()
    try:
        symbols = [r[0] for r in db.execute(text("SELECT symbol FROM tickers WHERE active = TRUE")).all()]
    finally:
        db.close()

    day_total = 0
    failures = 0
    for symbol in symbols:
        try:
            res = ingest_gdelt(symbol, start_date.isoformat(), end_date.isoformat())
            day_total += int(res.get("days_upserted", 0))
        except Exception as exc:
            failures += 1
            logger.warning("ingest_gdelt failed for symbol", extra={"symbol": symbol, "error": str(exc)})
    logger.info("ingest_gdelt_all complete", extra={"symbols": len(symbols), "days": day_total, "failures": failures})
    return {"status": "ok", "symbols": len(symbols), "days_upserted": day_total, "failures": failures}
