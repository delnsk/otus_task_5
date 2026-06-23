from bybit_mcp.infrastructure.bybit.parser import parse_kline_row, parse_klines_response


def test_parse_kline_row():
    row = ["1719000000000", "67000", "67100", "66900", "67050", "123.45", "8278935"]
    candle = parse_kline_row(row)
    assert candle.timestamp_ms == 1719000000000
    assert candle.open == 67000.0
    assert candle.high == 67100.0
    assert candle.low == 66900.0
    assert candle.close == 67050.0
    assert candle.volume == 123.45


def test_parse_klines_response_ascending(fixture_candles):
    assert len(fixture_candles) == 500
    assert fixture_candles[0].timestamp_ms < fixture_candles[-1].timestamp_ms


def test_parse_klines_response_from_raw():
    rows = [
        ["1719000300000", "1", "2", "0.5", "1.5", "10", "15"],
        ["1719000000000", "1", "2", "0.5", "1.5", "10", "15"],
    ]
    candles = parse_klines_response(rows)
    assert candles[0].timestamp_ms == 1719000000000
    assert candles[1].timestamp_ms == 1719000300000
