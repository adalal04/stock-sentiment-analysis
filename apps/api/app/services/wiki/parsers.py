from datetime import datetime


def parse_pageviews(payload: dict) -> list[dict]:
    out: list[dict] = []
    for item in payload.get("items", []):
        ts = item.get("timestamp")
        if not ts:
            continue
        day = datetime.strptime(ts[:8], "%Y%m%d").date()
        out.append({"date": day, "views": int(item.get("views", 0))})
    return out
