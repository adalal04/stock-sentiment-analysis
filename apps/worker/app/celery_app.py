from celery import Celery
from celery.schedules import crontab

from app.settings import settings

celery = Celery("mat", broker=settings.redis_url, backend=settings.redis_url)
celery.conf.timezone = "UTC"
celery.conf.imports = [
    "app.tasks.ingest_prices",
    "app.tasks.ingest_gdelt",
    "app.tasks.ingest_wiki",
    "app.tasks.ingest_sec",
    "app.tasks.build_daily_signals",
]

celery.conf.beat_schedule = {
    "prices_daily": {"task": "app.tasks.ingest_prices.ingest_prices_all", "schedule": crontab(minute=30, hour=6)},
    "gdelt_daily": {"task": "app.tasks.ingest_gdelt.ingest_gdelt_all", "schedule": crontab(minute=0, hour=7)},
    "wiki_daily": {"task": "app.tasks.ingest_wiki.ingest_wiki_all", "schedule": crontab(minute=15, hour=7)},
    "sec_daily": {"task": "app.tasks.ingest_sec.ingest_sec_all", "schedule": crontab(minute=30, hour=7)},
    "signals_daily": {"task": "app.tasks.build_daily_signals.build_daily_signals_all", "schedule": crontab(minute=0, hour=8)},
}
