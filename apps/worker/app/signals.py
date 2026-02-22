from datetime import date

import numpy as np


def rolling_z(values: list[float | None], window: int = 60) -> list[float | None]:
    out: list[float | None] = []
    for i, v in enumerate(values):
        if v is None:
            out.append(None)
            continue
        hist = [x for x in values[max(0, i - window) : i] if x is not None]
        if len(hist) < 5:
            out.append(None)
            continue
        mu = float(np.mean(hist))
        sd = float(np.std(hist))
        out.append(0.0 if sd == 0 else (v - mu) / sd)
    return out


def build_signals(
    days: list[date],
    closes: dict[date, float],
    news: dict[date, int],
    wiki: dict[date, int],
    sec: dict[date, int],
    w_wiki: float,
    w_news: float,
    w_sec: float,
) -> list[dict]:
    days = sorted(days)
    rets: list[float | None] = []
    news_vals: list[float | None] = []
    wiki_vals: list[float | None] = []

    prev = None
    for d in days:
        c = closes.get(d)
        rets.append(None if (c is None or prev in (None, 0)) else c / prev - 1)
        prev = c if c is not None else prev
        news_vals.append(float(news[d]) if d in news else None)
        wiki_vals.append(float(wiki[d]) if d in wiki else None)

    z_news = rolling_z(news_vals)
    z_wiki = rolling_z(wiki_vals)

    out = []
    for i, d in enumerate(days):
        sec_count = int(sec.get(d, 0))
        spike = None
        if z_news[i] is not None or z_wiki[i] is not None or sec_count > 0:
            spike = (w_news * (z_news[i] or 0.0)) + (w_wiki * (z_wiki[i] or 0.0)) + (w_sec if sec_count > 0 else 0.0)
        out.append(
            {
                "date": d,
                "return_1d": rets[i],
                "news_count": int(news[d]) if d in news else None,
                "wiki_views": int(wiki[d]) if d in wiki else None,
                "sec_event_count": sec_count,
                "z_news": z_news[i],
                "z_wiki": z_wiki[i],
                "spike_index": spike,
            }
        )
    return out
