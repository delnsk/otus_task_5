from bybit_mcp.infrastructure.analytics.zigzag import build_zigzag
from tests.conftest import make_swing_candles


def test_zigzag_returns_alternating_pivots():
    candles = make_swing_candles(60)
    pivots = build_zigzag(candles, depth=3, deviation_pct=0.1)
    assert len(pivots) >= 2
    for i in range(1, len(pivots)):
        assert pivots[i].type != pivots[i - 1].type


def test_zigzag_insufficient_data():
    candles = make_swing_candles(5)
    pivots = build_zigzag(candles, depth=12, deviation_pct=0.5)
    assert pivots == []
