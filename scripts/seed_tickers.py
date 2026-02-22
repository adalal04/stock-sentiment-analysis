import sys
from pathlib import Path

from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "api"))
from app.settings import settings  # noqa: E402

engine = create_engine(settings.database_url)

SEED = [
    ("AAPL", "Apple Inc.", "0000320193", "Apple_Inc.", '("Apple" OR "Apple Inc" OR AAPL)'),
    ("MSFT", "Microsoft Corporation", "0000789019", "Microsoft", '("Microsoft" OR MSFT)'),
    ("AMZN", "Amazon.com, Inc.", "0001018724", "Amazon_(company)", '("Amazon" OR AMZN)'),
    ("NVDA", "NVIDIA Corporation", "0001045810", "Nvidia", '("NVIDIA" OR NVDA)'),
    ("TSLA", "Tesla, Inc.", "0001318605", "Tesla,_Inc.", '("Tesla" OR TSLA)'),
    ("META", "Meta Platforms, Inc.", "0001326801", "Meta_Platforms", '("Meta Platforms" OR META OR Facebook)'),
]


def run() -> None:
    with engine.begin() as conn:
        for symbol, name, cik, wiki_title, gdelt_query in SEED:
            conn.execute(
                text(
                    """
                    INSERT INTO tickers (id, symbol, name, cik, wiki_title, gdelt_query, active)
                    VALUES (gen_random_uuid(), :symbol, :name, :cik, :wiki_title, :gdelt_query, TRUE)
                    ON CONFLICT (symbol)
                    DO UPDATE SET name=:name, cik=:cik, wiki_title=:wiki_title, gdelt_query=:gdelt_query, active=TRUE
                    """
                ),
                {
                    "symbol": symbol,
                    "name": name,
                    "cik": cik,
                    "wiki_title": wiki_title,
                    "gdelt_query": gdelt_query,
                },
            )


if __name__ == "__main__":
    run()
