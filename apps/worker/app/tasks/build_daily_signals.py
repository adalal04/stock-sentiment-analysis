from datetime import datetime, timedelta

from celery.utils.log import get_task_logger
from sqlalchemy import text

from app.celery_app import celery
from app.db import SessionLocal
from app.settings import settings
from app.signals import build_signals

logger = get_task_logger(__name__)


@celery.task
def build_daily_signals(symbol: str, start_date: str, end_date: str) -> dict:
    from datetime import date

    s = date.fromisoformat(start_date)
    e = date.fromisoformat(end_date)

    db = SessionLocal()
    try:
        ticker = db.execute(text("SELECT id FROM tickers WHERE symbol = :symbol"), {"symbol": symbol.upper()}).mappings().first()
        if not ticker:
            return {"status": "skip", "reason": "ticker_not_found", "symbol": symbol.upper()}
        tid = ticker["id"]

        prices = {
            r[0]: float(r[1])
            for r in db.execute(
                text("SELECT date, close FROM price_bars WHERE ticker_id=:tid AND date BETWEEN :s AND :e ORDER BY date"),
                {"tid": tid, "s": s, "e": e},
            ).all()
        }
        news = {
            r[0]: int(r[1])
            for r in db.execute(
                text("SELECT date, article_count FROM news_agg WHERE ticker_id=:tid AND date BETWEEN :s AND :e"),
                {"tid": tid, "s": s, "e": e},
            ).all()
        }
        wiki = {
            r[0]: int(r[1])
            for r in db.execute(
                text("SELECT date, views FROM wiki_pageviews WHERE ticker_id=:tid AND date BETWEEN :s AND :e"),
                {"tid": tid, "s": s, "e": e},
            ).all()
        }
        sec = {
            r[0]: int(r[1])
            for r in db.execute(
                text(
                    "SELECT filed_at, COUNT(*) FROM sec_filings WHERE ticker_id=:tid AND filed_at BETWEEN :s AND :e GROUP BY filed_at"
                ),
                {"tid": tid, "s": s, "e": e},
            ).all()
        }

        all_days = sorted(set(prices.keys()) | set(news.keys()) | set(wiki.keys()) | set(sec.keys()))
        rows = build_signals(
            all_days,
            closes=prices,
            news=news,
            wiki=wiki,
            sec=sec,
            w_wiki=settings.spike_weight_wiki,
            w_news=settings.spike_weight_news,
            w_sec=settings.spike_weight_sec,
        )

        for row in rows:
            db.execute(
                text(
                    """
                    INSERT INTO daily_signals (ticker_id, date, return_1d, news_count, wiki_views, sec_event_count, z_news, z_wiki, spike_index)
                    VALUES (:ticker_id, :date, :return_1d, :news_count, :wiki_views, :sec_event_count, :z_news, :z_wiki, :spike_index)
                    ON CONFLICT (ticker_id, date)
                    DO UPDATE SET
                      return_1d=:return_1d,
                      news_count=:news_count,
                      wiki_views=:wiki_views,
                      sec_event_count=:sec_event_count,
                      z_news=:z_news,
                      z_wiki=:z_wiki,
                      spike_index=:spike_index
                    """
                ),
                {"ticker_id": tid, **row},
            )

        db.commit()
        return {"status": "ok", "symbol": symbol.upper(), "rows_upserted": len(rows)}
    finally:
        db.close()


@celery.task
def build_daily_signals_all() -> dict:
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=settings.default_lookback_days)

    db = SessionLocal()
    try:
        symbols = [r[0] for r in db.execute(text("SELECT symbol FROM tickers WHERE active = TRUE")).all()]
    finally:
        db.close()

    total = 0
    for symbol in symbols:
        res = build_daily_signals(symbol, start_date.isoformat(), end_date.isoformat())
        total += int(res.get("rows_upserted", 0))
    logger.info("build_daily_signals_all complete", extra={"symbols": len(symbols), "rows": total})
    return {"status": "ok", "symbols": len(symbols), "rows_upserted": total}
