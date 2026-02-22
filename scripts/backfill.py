from celery import Celery

celery = Celery(broker="redis://localhost:6379/0")


def run(symbol: str = "AAPL") -> None:
    celery.send_task("app.tasks.ingest_prices.ingest_prices", args=[symbol, "2024-01-01", "2026-12-31"])
    celery.send_task("app.tasks.ingest_gdelt.ingest_gdelt", args=[symbol, "2024-01-01", "2026-12-31"])
    celery.send_task("app.tasks.ingest_wiki.ingest_wiki", args=[symbol, "2024-01-01", "2026-12-31"])
    celery.send_task("app.tasks.ingest_sec.ingest_sec", args=[symbol])
    celery.send_task("app.tasks.build_daily_signals.build_daily_signals", args=[symbol, "2024-01-01", "2026-12-31"])


if __name__ == "__main__":
    run()
