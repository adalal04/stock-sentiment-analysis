import numpy as np


def _corr(a: list[float], b: list[float]) -> float | None:
    if len(a) < 3 or len(b) < 3:
        return None
    arr_a = np.array(a, dtype=float)
    arr_b = np.array(b, dtype=float)
    val = np.corrcoef(arr_a, arr_b)[0, 1]
    if np.isnan(val):
        return None
    return float(val)


def compute_leadlag(points: list[dict], max_lag_days: int) -> list[dict]:
    returns = [p["return_1d"] for p in points]
    news = [float(p["news_count"]) if p["news_count"] is not None else None for p in points]
    wiki = [float(p["wiki_views"]) if p["wiki_views"] is not None else None for p in points]
    spike = [p["spike_index"] for p in points]

    out: list[dict] = []
    for lag in range(0, max_lag_days + 1):
        idx = list(range(lag, len(points)))
        r = [returns[i] for i in idx]

        n_pairs = [(news[i - lag], r[j]) for j, i in enumerate(idx) if news[i - lag] is not None and r[j] is not None]
        w_pairs = [(wiki[i - lag], r[j]) for j, i in enumerate(idx) if wiki[i - lag] is not None and r[j] is not None]
        s_pairs = [(spike[i - lag], r[j]) for j, i in enumerate(idx) if spike[i - lag] is not None and r[j] is not None]

        out.append(
            {
                "lag_days": lag,
                "corr_returns_news": _corr([x for x, _ in n_pairs], [y for _, y in n_pairs]),
                "corr_returns_wiki": _corr([x for x, _ in w_pairs], [y for _, y in w_pairs]),
                "corr_returns_spike": _corr([x for x, _ in s_pairs], [y for _, y in s_pairs]),
            }
        )
    return out
