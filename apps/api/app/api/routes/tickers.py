from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.ticker import Ticker
from app.db.session import get_db

router = APIRouter(tags=["tickers"])


class TickerOut(BaseModel):
    symbol: str
    name: str
    cik: str | None
    wiki_title: str | None
    gdelt_query: str
    active: bool


@router.get("/tickers")
def list_tickers(search: str = Query("", max_length=64), db: Session = Depends(get_db)) -> dict:
    stmt = select(Ticker).limit(50)
    if search:
        s = f"%{search}%"
        stmt = stmt.where(Ticker.symbol.ilike(s) | Ticker.name.ilike(s))
    rows = db.scalars(stmt).all()
    data = [TickerOut(**{"symbol": r.symbol, "name": r.name, "cik": r.cik, "wiki_title": r.wiki_title, "gdelt_query": r.gdelt_query, "active": r.active}).model_dump() for r in rows]
    return {"data": data, "meta": {"count": len(data)}, "errors": []}


@router.get("/tickers/{symbol}")
def get_ticker(symbol: str, db: Session = Depends(get_db)) -> dict:
    row = db.scalar(select(Ticker).where(Ticker.symbol == symbol.upper()))
    if not row:
        return {"data": None, "meta": {"symbol": symbol.upper()}, "errors": ["ticker_not_found"]}
    data = TickerOut(
        symbol=row.symbol,
        name=row.name,
        cik=row.cik,
        wiki_title=row.wiki_title,
        gdelt_query=row.gdelt_query,
        active=row.active,
    ).model_dump()
    return {"data": data, "meta": {"symbol": row.symbol}, "errors": []}
