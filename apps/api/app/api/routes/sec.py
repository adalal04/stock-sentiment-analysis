from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.db.models.sec_filing import SecFiling
from app.db.models.ticker import Ticker
from app.db.session import get_db

router = APIRouter(tags=["sec"])


@router.get("/tickers/{symbol}/sec/filings")
def sec_filings(
    symbol: str,
    from_: date = Query(alias="from"),
    to: date = Query(),
    forms: str = Query(""),
    db: Session = Depends(get_db),
) -> dict:
    ticker = db.scalar(select(Ticker).where(Ticker.symbol == symbol.upper()))
    if not ticker:
        return {"data": [], "meta": {"symbol": symbol.upper()}, "errors": ["ticker_not_found"]}

    stmt = (
        select(SecFiling)
        .where(and_(SecFiling.ticker_id == ticker.id, SecFiling.filed_at >= from_, SecFiling.filed_at <= to))
        .order_by(SecFiling.filed_at.desc())
    )
    selected_forms = [f.strip().upper() for f in forms.split(",") if f.strip()]
    if selected_forms:
        stmt = stmt.where(SecFiling.form_type.in_(selected_forms))

    rows = db.scalars(stmt).all()
    data = [
        {
            "filed_at": r.filed_at.isoformat(),
            "form_type": r.form_type,
            "accession_number": r.accession_number,
            "filing_url": r.filing_url,
            "primary_doc_url": r.primary_doc_url,
        }
        for r in rows
    ]
    return {"data": data, "meta": {"symbol": ticker.symbol, "count": len(data)}, "errors": []}
