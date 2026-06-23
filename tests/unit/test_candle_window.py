from bybit_mcp.infrastructure.analytics.candle_window import for_analysis, last_closed, window_24h
from tests.conftest import make_candle


def test_for_analysis_excludes_last():
    candles = [make_candle(i) for i in range(10)]
    analysis = for_analysis(candles)
    assert len(analysis) == 9
    assert analysis[-1].timestamp_ms == candles[-2].timestamp_ms


def test_for_analysis_single_candle():
    assert for_analysis([make_candle(0)]) == []


def test_window_24h_limits():
    candles = [make_candle(i) for i in range(300)]
    window = window_24h(candles)
    assert len(window) == 288


def test_last_closed():
    candles = [make_candle(i) for i in range(5)]
    closed = last_closed(candles)
    assert closed is not None
    assert closed.timestamp_ms == candles[-2].timestamp_ms
