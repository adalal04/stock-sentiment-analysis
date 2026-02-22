from datetime import date

from pandas_datareader import data as pdr

from app.services.prices.provider import PriceProvider


class StooqReader(PriceProvider):
    def _normalize_symbol(self, symbol: str) -> str:
        return symbol if "." in symbol else f"{symbol}.US"

    def fetch_daily(self, symbol: str, start_date: date, end_date: date) -> list[dict]:
        df = pdr.DataReader(self._normalize_symbol(symbol.upper()), "stooq", start_date, end_date)
        if df.empty:
            return []
        df = df.sort_index(ascending=True)

        out: list[dict] = []
        for idx, row in df.iterrows():
            out.append(
                {
                    "date": idx.date(),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": None if row.get("Volume") is None else int(row["Volume"]),
                }
            )
        return out
