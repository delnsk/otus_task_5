from bybit_mcp.infrastructure.analytics.volume import detect_volume_anomalies
from tests.conftest import make_candle


def test_volume_anomalies_on_fixture(fixture_candles):
    result = detect_volume_anomalies(fixture_candles)
    assert "has_anomalies" in result
    assert result["parameters"]["sma_period"] == 21
    assert result["exclude_incomplete"] is True


def test_exclude_incomplete_candle_from_anomalies():
    candles = [make_candle(i, volume=1000.0) for i in range(300)]
    # Last (incomplete) candle with extreme volume must not count
    last = candles[-1]
    candles[-1] = make_candle(
        299,
        base_price=last.close,
        volume=1_000_000.0,
    )
    result = detect_volume_anomalies(candles)
    timestamps = {a["timestamp_ms"] for a in result["anomalies"]}
    assert candles[-1].timestamp_ms not in timestamps
