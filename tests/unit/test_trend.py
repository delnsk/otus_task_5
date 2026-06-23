from bybit_mcp.infrastructure.analytics.candle_window import for_analysis
from bybit_mcp.infrastructure.analytics.trend import classify_trend
from tests.conftest import make_swing_candles


def test_classify_trend_returns_fields():
    candles = for_analysis(make_swing_candles(80))
    result = classify_trend(candles, depth=3, deviation_pct=0.1)
    assert result["trend"] in {"Восходящий", "Нисходящий", "Боковой"}
    assert result["trend_en"] in {"uptrend", "downtrend", "sideways"}
    assert "confidence" in result
    assert "pivots" in result
