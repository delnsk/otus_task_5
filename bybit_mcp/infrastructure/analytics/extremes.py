from typing import Any

from bybit_mcp.domain.exceptions import AppError, ErrorCode
from bybit_mcp.domain.models import Candle
from bybit_mcp.infrastructure.analytics.candle_window import last_closed, window_24h


def compute_24h_extremes(candles: list[Candle]) -> dict[str, Any]:
    window = window_24h(candles)
    if not window:
        raise AppError(
            ErrorCode.INSUFFICIENT_DATA,
            "Not enough closed candles for 24h extremes.",
        )

    high_candle = max(window, key=lambda c: c.high)
    low_candle = min(window, key=lambda c: c.low)
    closed = last_closed(candles)
    last_price = closed.close if closed else window[-1].close

    high_price = high_candle.high
    low_price = low_candle.low
    range_abs = high_price - low_price
    range_pct = (range_abs / low_price * 100) if low_price else 0.0

    distance_from_high = (
        (high_price - last_price) / high_price * 100 if high_price else 0.0
    )
    distance_from_low = (
        (last_price - low_price) / low_price * 100 if low_price else 0.0
    )

    return {
        "period_hours": 24,
        "high": {
            "price": high_price,
            "timestamp_ms": high_candle.timestamp_ms,
        },
        "low": {
            "price": low_price,
            "timestamp_ms": low_candle.timestamp_ms,
        },
        "last_price": last_price,
        "range": {
            "absolute": round(range_abs, 8),
            "percent": round(range_pct, 4),
        },
        "distance_from_high_pct": round(distance_from_high, 4),
        "distance_from_low_pct": round(distance_from_low, 4),
        "candles_in_window": len(window),
    }
