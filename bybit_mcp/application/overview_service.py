from datetime import UTC, datetime
from typing import Any

from bybit_mcp.application.analysis_service import AnalysisService
from bybit_mcp.application.kline_service import KlineService
from bybit_mcp.config import CANDLES_PER_24H, Settings
from bybit_mcp.domain.exceptions import AppError
from bybit_mcp.domain.models import Candle
from bybit_mcp.infrastructure.analytics.candle_window import last_closed, window_24h


class OverviewService:
    def __init__(
        self,
        kline_service: KlineService,
        analysis_service: AnalysisService,
        settings: Settings,
    ) -> None:
        self._kline_service = kline_service
        self._analysis_service = analysis_service
        self._settings = settings

    def get_market_overview(
        self,
        symbol: str,
        include_candles: bool = False,
        candles_tail: int = 20,
    ) -> dict[str, Any]:
        candles = self._kline_service.fetch_candles(symbol)
        warnings: list[str] = []

        quote = self._build_quote(candles, include_candles, candles_tail)

        trend_data: dict[str, Any] | None = None
        extremes_data: dict[str, Any] | None = None
        volume_data: dict[str, Any] | None = None

        try:
            trend_data = self._analysis_service.get_trend(candles)
        except AppError as exc:
            warnings.append(f"trend: {exc.message}")

        try:
            extremes_data = self._analysis_service.get_extremes(candles)
        except AppError as exc:
            warnings.append(f"extremes_24h: {exc.message}")

        try:
            volume_data = self._analysis_service.detect_volume_anomalies(candles)
        except AppError as exc:
            warnings.append(f"volume_anomalies: {exc.message}")

        summary = self._build_summary(symbol, quote, trend_data, extremes_data, volume_data)
        generated_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

        return {
            "symbol": symbol.upper(),
            "exchange": "bybit",
            "category": self._settings.bybit_category,
            "interval": self._settings.kline_interval,
            "generated_at_utc": generated_at,
            "summary": summary,
            "quote": quote,
            "trend": trend_data,
            "extremes_24h": extremes_data,
            "volume_anomalies": volume_data,
            "warnings": warnings,
        }

    def _build_quote(
        self,
        candles: list[Candle],
        include_candles: bool,
        candles_tail: int,
    ) -> dict[str, Any]:
        closed = last_closed(candles)
        last_candle = closed or candles[-1]
        last_price = last_candle.close

        change_24h = self._compute_change_24h(candles, last_price)

        if include_candles:
            candle_list = [c.to_dict() for c in candles]
            tail = []
        else:
            candle_list = []
            tail = [c.to_dict() for c in candles[-candles_tail:]]

        return {
            "last_price": last_price,
            "last_candle": last_candle.to_dict(),
            "change_24h": change_24h,
            "candles_count": len(candles),
            "candles": candle_list,
            "candles_tail": tail,
            "meta": {
                "first_timestamp_ms": candles[0].timestamp_ms if candles else None,
                "last_timestamp_ms": candles[-1].timestamp_ms if candles else None,
                "include_candles": include_candles,
                "candles_tail": candles_tail,
            },
        }

    def _compute_change_24h(self, candles: list[Candle], last_price: float) -> dict[str, float]:
        window = window_24h(candles)
        if len(window) >= CANDLES_PER_24H:
            ref_price = window[0].open
        elif window:
            ref_price = window[0].open
        else:
            ref_price = last_price

        absolute = last_price - ref_price
        percent = (absolute / ref_price * 100) if ref_price else 0.0
        return {
            "absolute": round(absolute, 8),
            "percent": round(percent, 4),
        }

    def _build_summary(
        self,
        symbol: str,
        quote: dict[str, Any],
        trend: dict[str, Any] | None,
        extremes: dict[str, Any] | None,
        volume: dict[str, Any] | None,
    ) -> str:
        parts = [
            f"{symbol.upper()} (Bybit {self._settings.bybit_category}, {self._settings.kline_interval}m): "
            f"цена {quote['last_price']}"
        ]

        if trend:
            parts.append(f"тренд {trend['trend']} ({trend['confidence']})")
        else:
            parts.append("тренд: n/a")

        if extremes:
            parts.append(
                f"24h: high {extremes['high']['price']}, low {extremes['low']['price']}, "
                f"диапазон {extremes['range']['percent']}%"
            )
        else:
            parts.append("24h: n/a")

        if volume:
            if volume["has_anomalies"]:
                latest = volume.get("latest_anomaly") or {}
                ratio = latest.get("spike_ratio", "?")
                parts.append(
                    f"Аномалии объёма за 24h: да ({volume['anomaly_count']} всплесков), "
                    f"последний {ratio}× SMA"
                )
            else:
                parts.append("Аномалии объёма за 24h: нет")
        else:
            parts.append("объём: n/a")

        return ". ".join(parts) + "."
