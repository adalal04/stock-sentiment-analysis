from app.services.analytics.leadlag import compute_leadlag


def test_leadlag_output_shape():
    points = [
        {"date": None, "return_1d": 0.01, "news_count": 10, "wiki_views": 1000, "spike_index": 1.1},
        {"date": None, "return_1d": -0.02, "news_count": 12, "wiki_views": 1200, "spike_index": 1.3},
        {"date": None, "return_1d": 0.03, "news_count": 8, "wiki_views": 900, "spike_index": 0.9},
        {"date": None, "return_1d": 0.04, "news_count": 15, "wiki_views": 1500, "spike_index": 1.8},
    ]
    out = compute_leadlag(points, max_lag_days=2)
    assert len(out) == 3
    assert out[0]["lag_days"] == 0
