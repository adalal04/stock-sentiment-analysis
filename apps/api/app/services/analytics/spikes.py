import numpy as np


def rolling_z(values: list[float | None], window: int = 60) -> list[float | None]:
    out: list[float | None] = []
    cleaned = [None if v is None else float(v) for v in values]
    for i, val in enumerate(cleaned):
        if val is None or i < 2:
            out.append(None)
            continue
        start = max(0, i - window)
        hist = [x for x in cleaned[start:i] if x is not None]
        if len(hist) < 5:
            out.append(None)
            continue
        mu = float(np.mean(hist))
        sd = float(np.std(hist))
        if sd == 0:
            out.append(0.0)
            continue
        out.append((val - mu) / sd)
    return out
