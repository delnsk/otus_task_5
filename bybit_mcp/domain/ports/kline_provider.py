from typing import Protocol

from bybit_mcp.domain.models import Candle


class KlineProvider(Protocol):
    def fetch_klines(self, symbol: str) -> list[Candle]:
        """Fetch klines for the given symbol (ascending by time)."""
        ...
