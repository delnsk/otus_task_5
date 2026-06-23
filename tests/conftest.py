import json
from pathlib import Path

import pytest

from bybit_mcp.config import Settings
from bybit_mcp.domain.models import Candle
from bybit_mcp.domain.ports.kline_provider import KlineProvider
from bybit_mcp.infrastructure.bybit.parser import parse_klines_response

FIXTURES_DIR = Path(__file__).parent / "fixtures"


class FakeKlineProvider:
    def __init__(self, candles: list[Candle]) -> None:
        self._candles = candles

    def fetch_klines(self, symbol: str) -> list[Candle]:
        return list(self._candles)


@pytest.fixture
def settings() -> Settings:
    return Settings(
        bybit_base_url="https://api.bybit.com",
        bybit_category="spot",
        kline_interval="5",
        kline_limit=500,
        log_level="INFO",
        exclude_incomplete_candle=True,
    )


@pytest.fixture
def fixture_candles() -> list[Candle]:
    path = FIXTURES_DIR / "btcusdt_spot_klines.json"
    with path.open(encoding="utf-8") as f:
        payload = json.load(f)
    return parse_klines_response(payload["result"]["list"])


def make_candle(
    index: int,
    *,
    base_price: float = 100.0,
    volume: float = 1000.0,
    interval_ms: int = 300_000,
) -> Candle:
    ts = 1_700_000_000_000 + index * interval_ms
    price = base_price + index * 0.5
    return Candle(
        timestamp_ms=ts,
        open=price,
        high=price + 1.0,
        low=price - 1.0,
        close=price + 0.2,
        volume=volume,
        turnover=price * volume,
    )


def make_swing_candles(count: int = 80) -> list[Candle]:
    """Candles with clear peaks and troughs for ZigZag tests."""
    candles: list[Candle] = []
    price = 100.0
    direction = 1
    for i in range(count):
        if i > 0 and i % 8 == 0:
            direction *= -1
        price += direction * 4.0
        high = price + 2.0
        low = price - 2.0
        candles.append(
            Candle(
                timestamp_ms=1_700_000_000_000 + i * 300_000,
                open=price - direction,
                high=high,
                low=low,
                close=price,
                volume=1000.0 + i * 5,
                turnover=price * 1000,
            )
        )
    return candles
