from bybit_mcp.config import CANDLES_PER_24H
from bybit_mcp.domain.models import Candle


def for_analysis(candles: list[Candle]) -> list[Candle]:
    """Return candles excluding the last (potentially incomplete) bar."""
    if len(candles) <= 1:
        return []
    return candles[:-1]


def window_24h(candles: list[Candle]) -> list[Candle]:
    """Last 24h of closed candles (up to CANDLES_PER_24H)."""
    closed = for_analysis(candles)
    if not closed:
        return []
    return closed[-CANDLES_PER_24H:]


def last_closed(candles: list[Candle]) -> Candle | None:
    """Most recent fully closed candle."""
    closed = for_analysis(candles)
    if not closed:
        return None
    return closed[-1]
