# Market Attention Tracker

Daily-only tracker for US equities combining price bars, GDELT news attention, Wikimedia pageviews, and SEC filings.

## Stack
- `apps/api`: FastAPI + SQLAlchemy
- `apps/worker`: Celery worker/beat for ingestion + signal build
- `apps/web`: Next.js dashboard
- `infra`: Postgres/Timescale + Redis + Compose

## No-key default
This project is designed to run without paid API keys.
- Prices: Stooq via `pandas-datareader`
- News: GDELT DOC 2.0 API
- Wiki: Wikimedia Pageviews API
- SEC: EDGAR `data.sec.gov` submissions JSON (requires polite `User-Agent`)

## Quick start
1. Copy `.env.example` to `.env`
2. `docker compose -f infra/docker-compose.yml up --build`
3. Run migrations (Alembic) to create schema:
   - `docker compose -f infra/docker-compose.yml exec api alembic upgrade head`
4. Seed initial tickers: `docker compose -f infra/docker-compose.yml exec api python scripts/seed_tickers.py`
5. Open API `http://localhost:8000/api/v1/health` and web `http://localhost:3000`

## Local run pipeline (copy/paste)
Use this when you want to boot and view the app locally.

1. Start services:
   - `docker compose -f infra/docker-compose.yml up --build`
2. In another terminal, run pipeline tasks:
   - `docker compose -f infra/docker-compose.yml exec worker celery -A app.celery_app call app.tasks.ingest_prices.ingest_prices_all`
   - `docker compose -f infra/docker-compose.yml exec worker celery -A app.celery_app call app.tasks.ingest_wiki.ingest_wiki_all`
   - `docker compose -f infra/docker-compose.yml exec worker celery -A app.celery_app call app.tasks.ingest_sec.ingest_sec_all`
   - `docker compose -f infra/docker-compose.yml exec worker celery -A app.celery_app call app.tasks.ingest_gdelt.ingest_gdelt_all`
   - `docker compose -f infra/docker-compose.yml exec worker celery -A app.celery_app call app.tasks.build_daily_signals.build_daily_signals_all`
3. Verify data:
   - `for s in AAPL MSFT AMZN NVDA TSLA META; do curl -s "http://localhost:8000/api/v1/tickers/$s/series?from=2025-01-01&to=2026-02-19" | jq -r '.data | "\(.symbol) news=\(.news|length) signals=\(.signals|length)"'; done`
4. Open browser:
   - Web: `http://localhost:3000`
   - API docs: `http://localhost:8000/docs`

If one symbol shows `news=0`, rerun just that symbol and then rebuild signals:
- `docker compose -f infra/docker-compose.yml exec worker celery -A app.celery_app call app.tasks.ingest_gdelt.ingest_gdelt --args='["META","2025-01-01","2026-02-19"]'`
- `docker compose -f infra/docker-compose.yml exec worker celery -A app.celery_app call app.tasks.build_daily_signals.build_daily_signals_all`

## API endpoints
- `GET /api/v1/tickers?search=app`
- `GET /api/v1/tickers/{symbol}`
- `GET /api/v1/tickers/{symbol}/series?from=YYYY-MM-DD&to=YYYY-MM-DD`
- `GET /api/v1/tickers/{symbol}/news?date=YYYY-MM-DD&limit=200`
- `GET /api/v1/tickers/{symbol}/sec/filings?from=...&to=...&forms=8-K,10-Q`
- `GET /api/v1/tickers/{symbol}/analytics/leadlag?from=...&to=...&max_lag_days=30`

## Celery schedules (UTC)
- Prices: 06:30
- GDELT: 07:00
- Wikipedia: 07:15
- SEC: 07:30
- Daily signals: 08:00

## Compliance and source notes
- SEC EDGAR `data.sec.gov` submissions endpoints do not require API keys, but requests should include a descriptive `User-Agent` and be rate-limited.
- GDELT ArtList is used for drilldown; TimelineVolRaw is used as daily count source.
- Wikimedia pageviews are queried in daily granularity.

## Remaining work for production hardening
- Add Alembic initial migration and CI migration checks
- Add integration tests with a temporary Postgres service
- Add Redis-backed distributed rate limiter for SEC/GDELT
- Add request tracing/metrics export (Prometheus/OpenTelemetry)
