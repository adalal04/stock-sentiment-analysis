from app.services.analytics.spikes import rolling_z


def test_rolling_z_has_expected_length():
    out = rolling_z([1, 2, 3, 4, 5, 6, 7], window=3)
    assert len(out) == 7
