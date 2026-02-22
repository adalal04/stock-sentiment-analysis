from celery.utils.log import get_task_logger
from sqlalchemy import text

from app.celery_app import celery
from app.clients import sec_recent_filings
from app.db import SessionLocal

logger = get_task_logger(__name__)


@celery.task
def ingest_sec(symbol: str) -> dict:
    db = SessionLocal()
    try:
        ticker = db.execute(
            text("SELECT id, cik FROM tickers WHERE symbol = :symbol"),
            {"symbol": symbol.upper()},
        ).mappings().first()
        if not ticker or not ticker["cik"]:
            return {"status": "skip", "reason": "missing_cik", "symbol": symbol.upper()}

        filings = sec_recent_filings(ticker["cik"])
        for f in filings:
            db.execute(
                text(
                    """
                    INSERT INTO sec_filings (id, ticker_id, filed_at, form_type, accession_number, filing_url, primary_doc_url, raw_json)
                    VALUES (gen_random_uuid(), :ticker_id, :filed_at, :form_type, :accession_number, :filing_url, :primary_doc_url, CAST(:raw_json AS jsonb))
                    ON CONFLICT (ticker_id, accession_number)
                    DO UPDATE SET filed_at=:filed_at, form_type=:form_type, filing_url=:filing_url, primary_doc_url=:primary_doc_url, raw_json=CAST(:raw_json AS jsonb)
                    """
                ),
                {
                    "ticker_id": ticker["id"],
                    "filed_at": f["filed_at"],
                    "form_type": f["form_type"],
                    "accession_number": f["accession_number"],
                    "filing_url": f["filing_url"],
                    "primary_doc_url": f["primary_doc_url"],
                    "raw_json": __import__("json").dumps(f["raw_json"]),
                },
            )
        db.commit()
        return {"status": "ok", "symbol": symbol.upper(), "filings_upserted": len(filings)}
    finally:
        db.close()


@celery.task
def ingest_sec_all() -> dict:
    db = SessionLocal()
    try:
        symbols = [r[0] for r in db.execute(text("SELECT symbol FROM tickers WHERE active = TRUE")).all()]
    finally:
        db.close()

    total = 0
    for symbol in symbols:
        res = ingest_sec(symbol)
        total += int(res.get("filings_upserted", 0))
    logger.info("ingest_sec_all complete", extra={"symbols": len(symbols), "filings": total})
    return {"status": "ok", "symbols": len(symbols), "filings_upserted": total}
