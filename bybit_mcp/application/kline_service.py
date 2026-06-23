from typing import Any

from bybit_mcp.config import Settings
from bybit_mcp.domain.models import Candle
from bybit_mcp.domain.ports.kline_provider import KlineProvider


class KlineService:
    def __init__(self, provider: KlineProvider, settings: Settings) -> None:
        self._provider = provider
        self._settings = settings

    def fetch_candles(self, symbol: str) -> list[Candle]:
        return self._provider.fetch_klines(symbol)

    def get_klines(self, symbol: str) -> dict[str, Any]:
        candles = self.fetch_candles(symbol)
        return self._build_response(candles)

    def _build_response(self, candles: list[Candle]) -> dict[str, Any]:
        return {
            "exchange": "bybit",
            "category": self._settings.bybit_category,
            "interval": self._settings.kline_interval,
            "count": len(candles),
            "candles": [c.to_dict() for c in candles],
            "meta": {
                "first_timestamp_ms": candles[0].timestamp_ms if candles else None,
                "last_timestamp_ms": candles[-1].timestamp_ms if candles else None,
                "requested_limit": self._settings.kline_limit,
            },
        }
