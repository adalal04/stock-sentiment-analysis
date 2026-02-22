from fastapi import APIRouter

from app.utils.metrics import metrics

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    return {"data": {"status": "ok"}, "meta": {}, "errors": []}


@router.get("/metrics")
def get_metrics() -> dict:
    return {"data": metrics.snapshot(), "meta": {}, "errors": []}
