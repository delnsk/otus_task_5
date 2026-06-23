from bybit_mcp.infrastructure.analytics.extremes import compute_24h_extremes
from tests.conftest import make_candle


def test_24h_extremes(fixture_candles):
    result = compute_24h_extremes(fixture_candles)
    assert result["period_hours"] == 24
    assert result["high"]["price"] >= result["low"]["price"]
    assert result["candles_in_window"] <= 288
    assert "distance_from_high_pct" in result


def test_extremes_on_synthetic():
    candles = [make_candle(i, base_price=100 + i) for i in range(300)]
    result = compute_24h_extremes(candles)
    assert result["high"]["price"] > result["low"]["price"]
