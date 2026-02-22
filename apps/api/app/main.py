import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import analytics, health, news, sec, series, tickers
from app.utils.logging import configure_json_logging
from app.utils.metrics import metrics

configure_json_logging()

app = FastAPI(title="Market Attention Tracker API", version="0.1.0")


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    if response.status_code == 429:
        metrics.inc("api_429_count")
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"data": None, "meta": {}, "errors": ["internal_error", str(exc)]})


app.include_router(health.router, prefix="/api/v1")
app.include_router(tickers.router, prefix="/api/v1")
app.include_router(series.router, prefix="/api/v1")
app.include_router(news.router, prefix="/api/v1")
app.include_router(sec.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
