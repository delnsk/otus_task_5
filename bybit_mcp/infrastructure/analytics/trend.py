from typing import Any

from bybit_mcp.config import TREND_PIVOT_COUNT, ZIGZAG_DEPTH, ZIGZAG_DEVIATION_PCT
from bybit_mcp.domain.exceptions import AppError, ErrorCode
from bybit_mcp.domain.models import Candle, Pivot
from bybit_mcp.infrastructure.analytics.zigzag import build_zigzag


def _majority_pairs(prices: list[float], higher: bool) -> bool:
    if len(prices) < 2:
        return False
    pairs = 0
    matches = 0
    for i in range(1, len(prices)):
        pairs += 1
        if higher and prices[i] > prices[i - 1]:
            matches += 1
        elif not higher and prices[i] < prices[i - 1]:
            matches += 1
    return pairs > 0 and matches > pairs / 2


def classify_trend(
    candles: list[Candle],
    depth: int = ZIGZAG_DEPTH,
    deviation_pct: float = ZIGZAG_DEVIATION_PCT,
) -> dict[str, Any]:
    pivots = build_zigzag(candles, depth=depth, deviation_pct=deviation_pct)
    if len(pivots) < 2:
        raise AppError(
            ErrorCode.INSUFFICIENT_DATA,
            f"Not enough pivot points for trend analysis (got {len(pivots)}, need >= 2).",
        )

    peaks = [p for p in pivots if p.type == "peak"]
    troughs = [p for p in pivots if p.type == "trough"]

    recent_peaks = [p.price for p in peaks[-3:]]
    recent_troughs = [p.price for p in troughs[-3:]]

    higher_highs = _majority_pairs(recent_peaks, higher=True) if len(recent_peaks) >= 2 else False
    higher_lows = _majority_pairs(recent_troughs, higher=True) if len(recent_troughs) >= 2 else False
    lower_highs = _majority_pairs(recent_peaks, higher=False) if len(recent_peaks) >= 2 else False
    lower_lows = _majority_pairs(recent_troughs, higher=False) if len(recent_troughs) >= 2 else False

    if higher_highs and higher_lows:
        trend = "Восходящий"
        trend_en = "uptrend"
    elif lower_highs and lower_lows:
        trend = "Нисходящий"
        trend_en = "downtrend"
    else:
        trend = "Боковой"
        trend_en = "sideways"

    pivot_pairs = min(len(recent_peaks), len(recent_troughs))
    if pivot_pairs >= 3 and (higher_highs == higher_lows or lower_highs == lower_lows):
        confidence = "high"
    elif pivot_pairs >= 2:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "trend": trend,
        "trend_en": trend_en,
        "confidence": confidence,
        "pivots": {
            "peaks": [{"price": p.price, "timestamp_ms": p.timestamp_ms} for p in peaks],
            "troughs": [{"price": p.price, "timestamp_ms": p.timestamp_ms} for p in troughs],
        },
        "analysis": {
            "higher_highs": higher_highs,
            "higher_lows": higher_lows,
            "lower_highs": lower_highs,
            "lower_lows": lower_lows,
        },
        "pivot_count": len(pivots),
        "min_pivots_required": TREND_PIVOT_COUNT,
    }


def pivot_to_dict(pivot: Pivot) -> dict:
    return pivot.to_dict()
