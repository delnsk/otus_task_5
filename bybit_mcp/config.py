import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

CANDLES_PER_24H = 288
VOLUME_SMA_PERIOD = 21
VOLUME_SPIKE_RATIO = 1.5
ZIGZAG_DEPTH = 12
ZIGZAG_DEVIATION_PCT = 0.5
TREND_PIVOT_COUNT = 4

ALLOWED_BYBIT_HOSTS = frozenset({"api.bybit.com", "api-testnet.bybit.com"})


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    bybit_base_url: str
    bybit_category: str
    kline_interval: str
    kline_limit: int
    log_level: str
    exclude_incomplete_candle: bool

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            bybit_base_url=os.getenv("BYBIT_BASE_URL", "https://api.bybit.com"),
            bybit_category=os.getenv("BYBIT_CATEGORY", "spot"),
            kline_interval=os.getenv("KLINE_INTERVAL", "5"),
            kline_limit=int(os.getenv("KLINE_LIMIT", "500")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            exclude_incomplete_candle=_env_bool("EXCLUDE_INCOMPLETE_CANDLE", True),
        )
