from datetime import UTC, date, datetime
from urllib.parse import quote

from pandas_datareader import data as pdr

from app.http import Http
from app.settings import settings


def stooq_daily(symbol: str, start_date: date, end_date: date) -> list[dict]:
    normalized = symbol if "." in symbol else f"{symbol}.US"
    df = pdr.DataReader(normalized, "stooq", start_date, end_date)
    if df.empty:
        return []
    df = df.sort_index(ascending=True)
    return [
        {
            "date": idx.date(),
            "open": float(row["Open"]),
            "high": float(row["High"]),
            "low": float(row["Low"]),
            "close": float(row["Close"]),
            "volume": None if row.get("Volume") is None else int(row["Volume"]),
        }
        for idx, row in df.iterrows()
    ]


def wiki_daily(wiki_title: str, start_date: date, end_date: date) -> list[dict]:
    article = quote(wiki_title, safe="")
    url = (
        "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
        "en.wikipedia.org/all-access/all-agents/"
        f"{article}/daily/{start_date.strftime('%Y%m%d')}00/{end_date.strftime('%Y%m%d')}00"
    )
    payload = Http(
        timeout=30.0,
        headers={
            "User-Agent": settings.sec_user_agent,
            "Accept": "application/json",
        },
    ).get_json(url)
    out: list[dict] = []
    for item in payload.get("items", []):
        ts = item.get("timestamp")
        if ts:
            out.append({"date": datetime.strptime(ts[:8], "%Y%m%d").date(), "views": int(item.get("views", 0))})
    return out


def gdelt_timeline(query: str, start_date: date, end_date: date) -> list[dict]:
    payload = Http(
        timeout=30.0,
        headers={
            "User-Agent": settings.sec_user_agent,
            "Accept": "application/json",
        },
    ).get_json(
        "https://api.gdeltproject.org/api/v2/doc/doc",
        params={
            "query": query,
            "mode": "TimelineVolRaw",
            "format": "json",
            "startdatetime": f"{start_date.strftime('%Y%m%d')}000000",
            "enddatetime": f"{end_date.strftime('%Y%m%d')}235959",
        },
    )
    out: list[dict] = []
    timeline = payload.get("timeline", [])
    points: list[dict] = []

    # GDELT can return either:
    # 1) timeline=[{date,value}, ...]
    # 2) timeline=[{series: "...", data:[{date,value}, ...]}, ...]
    for item in timeline:
        if isinstance(item, dict) and isinstance(item.get("data"), list):
            points.extend(item["data"])
        elif isinstance(item, dict):
            points.append(item)

    for point in points:
        dt_raw = point.get("date") or point.get("datetime")
        if not dt_raw:
            continue
        dt = _parse_gdelt_datetime(dt_raw)
        if not dt:
            continue
        value = point.get("value", 0)
        if isinstance(value, list) and value:
            value = value[0].get("value", 0)
        out.append({"date": dt.date(), "article_count": int(value), "norm_count": None})
    return out


def gdelt_artlist(query: str, start_date: date, end_date: date) -> list[dict]:
    payload = Http(
        timeout=30.0,
        headers={
            "User-Agent": settings.sec_user_agent,
            "Accept": "application/json",
        },
    ).get_json(
        "https://api.gdeltproject.org/api/v2/doc/doc",
        params={
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "maxrecords": settings.gdelt_maxrecords,
            "startdatetime": f"{start_date.strftime('%Y%m%d')}000000",
            "enddatetime": f"{end_date.strftime('%Y%m%d')}235959",
        },
    )
    out: list[dict] = []
    for a in payload.get("articles", []):
        url = a.get("url")
        if not url:
            continue
        seendate = a.get("seendate")
        published_at = _parse_gdelt_datetime(seendate) if seendate else None
        out.append(
            {
                "published_at": published_at,
                "title": a.get("title", ""),
                "url": url,
                "source_domain": a.get("domain"),
                "language": a.get("language"),
                "raw_json": a,
            }
        )
    return out


def _parse_gdelt_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    formats = (
        "%Y%m%d",
        "%Y%m%d%H%M%S",
        "%Y%m%dT%H%M%SZ",
        "%Y-%m-%dT%H:%M:%SZ",
    )
    for fmt in formats:
        try:
            parsed = datetime.strptime(value, fmt)
            return parsed.replace(tzinfo=UTC)
        except ValueError:
            continue
    return None


def sec_recent_filings(cik: str) -> list[dict]:
    cik10 = cik.zfill(10)
    payload = Http(timeout=30.0, headers={"User-Agent": settings.sec_user_agent, "Accept-Encoding": "gzip"}).get_json(
        f"https://data.sec.gov/submissions/CIK{cik10}.json"
    )
    recent = payload.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    filing_dates = recent.get("filingDate", [])
    accession_numbers = recent.get("accessionNumber", [])
    primary_docs = recent.get("primaryDocument", [])

    out: list[dict] = []
    n = min(len(forms), len(filing_dates), len(accession_numbers))
    cik_num = str(int(cik10))
    for i in range(n):
        accession = accession_numbers[i]
        accession_nodash = accession.replace("-", "")
        base = f"https://www.sec.gov/Archives/edgar/data/{cik_num}/{accession_nodash}/"
        out.append(
            {
                "filed_at": datetime.strptime(filing_dates[i], "%Y-%m-%d").date(),
                "form_type": forms[i],
                "accession_number": accession,
                "filing_url": f"{base}index.json",
                "primary_doc_url": f"{base}{primary_docs[i]}" if i < len(primary_docs) and primary_docs[i] else None,
                "raw_json": {
                    "form": forms[i],
                    "filingDate": filing_dates[i],
                    "accessionNumber": accession,
                    "primaryDocument": primary_docs[i] if i < len(primary_docs) else None,
                },
            }
        )
    return out
