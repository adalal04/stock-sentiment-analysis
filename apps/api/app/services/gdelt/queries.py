from app.db.models.ticker import Ticker


def query_for_ticker(ticker: Ticker) -> str:
    return ticker.gdelt_query
