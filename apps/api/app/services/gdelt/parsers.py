from datetime import UTC, datetime


def parse_timeline_volraw(payload: dict) -> list[dict]:
    out: list[dict] = []
    timeline = payload.get("timeline", [])
    for point in timeline:
        value = point.get("value", 0)
        if isinstance(value, list) and value:
            value = value[0].get("value", 0)
        dt_raw = point.get("date") or point.get("datetime")
        if not dt_raw:
            continue
        if len(dt_raw) == 8:
            dt = datetime.strptime(dt_raw, "%Y%m%d").replace(tzinfo=UTC)
        else:
            dt = datetime.strptime(dt_raw, "%Y%m%d%H%M%S").replace(tzinfo=UTC)
        out.append({"date": dt.date(), "article_count": int(value), "norm_count": None})
    return out


def parse_artlist(payload: dict) -> list[dict]:
    articles = payload.get("articles", [])
    out: list[dict] = []
    for a in articles:
        seendate = a.get("seendate")
        published_at = None
        if seendate:
            published_at = datetime.strptime(seendate, "%Y%m%d%H%M%S").replace(tzinfo=UTC)
        out.append(
            {
                "published_at": published_at,
                "title": a.get("title", ""),
                "url": a.get("url", ""),
                "source_domain": a.get("domain"),
                "language": a.get("language"),
                "raw_json": a,
            }
        )
    return [x for x in out if x["url"]]
