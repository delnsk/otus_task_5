from bybit_mcp.domain.models import Candle


def parse_kline_row(row: list[str] | list) -> Candle:
    """Parse a single Bybit kline row: [startTime, O, H, L, C, volume, turnover]."""
    return Candle(
        timestamp_ms=int(row[0]),
        open=float(row[1]),
        high=float(row[2]),
        low=float(row[3]),
        close=float(row[4]),
        volume=float(row[5]),
        turnover=float(row[6]),
    )


def parse_klines_response(rows: list[list[str]]) -> list[Candle]:
    """Parse Bybit list[] into ascending candles."""
    candles = [parse_kline_row(row) for row in rows]
    candles.sort(key=lambda c: c.timestamp_ms)
    return candles
