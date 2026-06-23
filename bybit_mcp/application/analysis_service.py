from typing import Any

from bybit_mcp.config import Settings
from bybit_mcp.domain.models import Candle
from bybit_mcp.infrastructure.analytics.candle_window import for_analysis
from bybit_mcp.infrastructure.analytics.extremes import compute_24h_extremes
from bybit_mcp.infrastructure.analytics.trend import classify_trend
from bybit_mcp.infrastructure.analytics.volume import detect_volume_anomalies


class AnalysisService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def _analysis_candles(self, candles: list[Candle]) -> list[Candle]:
        if self._settings.exclude_incomplete_candle:
            return for_analysis(candles)
        return candles

    def get_trend(self, candles: list[Candle]) -> dict[str, Any]:
        analysis_candles = self._analysis_candles(candles)
        result = classify_trend(analysis_candles)
        result["based_on_candles"] = len(analysis_candles)
        result["interval"] = self._settings.kline_interval
        result["exclude_incomplete"] = self._settings.exclude_incomplete_candle
        return result

    def get_extremes(self, candles: list[Candle]) -> dict[str, Any]:
        return compute_24h_extremes(candles)

    def detect_volume_anomalies(self, candles: list[Candle]) -> dict[str, Any]:
        return detect_volume_anomalies(self._analysis_candles(candles))
