from datetime import date

from app.services.analytics.spikes import rolling_z


def build_daily_signals(
    dates: list[date],
    closes: dict[date, float],
    news_counts: dict[date, int],
    wiki_views: dict[date, int],
    sec_counts: dict[date, int],
    w_wiki: float,
    w_news: float,
    w_sec: float,
) -> list[dict]:
    ordered = sorted(dates)
    returns: list[float | None] = []
    nvals: list[float | None] = []
    wvals: list[float | None] = []

    prev_close = None
    for d in ordered:
        close = closes.get(d)
        if close is None or prev_close in (None, 0):
            returns.append(None)
        else:
            returns.append(close / prev_close - 1)
        prev_close = close if close is not None else prev_close
        nvals.append(float(news_counts[d]) if d in news_counts else None)
        wvals.append(float(wiki_views[d]) if d in wiki_views else None)

    z_news = rolling_z(nvals, window=60)
    z_wiki = rolling_z(wvals, window=60)

    out: list[dict] = []
    for i, d in enumerate(ordered):
        sec_event_count = int(sec_counts.get(d, 0))
        zn = z_news[i]
        zw = z_wiki[i]
        spike = None
        if zn is not None or zw is not None or sec_event_count > 0:
            spike = (w_news * (zn or 0.0)) + (w_wiki * (zw or 0.0)) + (w_sec if sec_event_count > 0 else 0.0)
        out.append(
            {
                "date": d,
                "return_1d": returns[i],
                "news_count": int(news_counts[d]) if d in news_counts else None,
                "wiki_views": int(wiki_views[d]) if d in wiki_views else None,
                "sec_event_count": sec_event_count,
                "z_news": zn,
                "z_wiki": zw,
                "spike_index": spike,
            }
        )
    return out
