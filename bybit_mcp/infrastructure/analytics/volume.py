from typing import Any

import numpy as np
import talib

from bybit_mcp.config import VOLUME_SMA_PERIOD, VOLUME_SPIKE_RATIO
from bybit_mcp.domain.exceptions import AppError, ErrorCode
from bybit_mcp.domain.models import Candle
from bybit_mcp.infrastructure.analytics.candle_window import window_24h


def detect_volume_anomalies(
    candles: list[Candle],
    sma_period: int = VOLUME_SMA_PERIOD,
    spike_ratio: float = VOLUME_SPIKE_RATIO,
) -> dict[str, Any]:
    window = window_24h(candles)
    if len(window) < sma_period:
        raise AppError(
            ErrorCode.INSUFFICIENT_DATA,
            f"Need at least {sma_period} closed candles for volume SMA, got {len(window)}.",
        )

    volumes = np.array([c.volume for c in window], dtype=np.float64)
    sma = talib.SMA(volumes, timeperiod=sma_period)

    anomalies: list[dict[str, Any]] = []
    for i, candle in enumerate(window):
        sma_val = sma[i]
        if np.isnan(sma_val) or sma_val <= 0:
            continue
        ratio = candle.volume / sma_val
        if ratio > spike_ratio:
            anomalies.append(
                {
                    "timestamp_ms": candle.timestamp_ms,
                    "volume": round(candle.volume, 8),
                    "volume_sma": round(float(sma_val), 8),
                    "spike_ratio": round(float(ratio), 4),
                    "close": candle.close,
                }
            )

    latest = anomalies[-1] if anomalies else None
    return {
        "has_anomalies": len(anomalies) > 0,
        "anomaly_count": len(anomalies),
        "period_hours": 24,
        "parameters": {
            "sma_period": sma_period,
            "spike_threshold_ratio": spike_ratio,
        },
        "anomalies": anomalies,
        "latest_anomaly": (
            {
                "timestamp_ms": latest["timestamp_ms"],
                "spike_ratio": latest["spike_ratio"],
            }
            if latest
            else None
        ),
        "exclude_incomplete": True,
    }
