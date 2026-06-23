import logging
import re
import time
from urllib.parse import urlparse

import httpx

from bybit_mcp.config import ALLOWED_BYBIT_HOSTS, Settings
from bybit_mcp.domain.exceptions import AppError, ErrorCode
from bybit_mcp.domain.models import Candle
from bybit_mcp.infrastructure.bybit.parser import parse_klines_response

logger = logging.getLogger(__name__)

_SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")
_RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class BybitKlineProvider:
    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        self._settings = settings
        self._validate_base_url(settings.bybit_base_url)
        self._client = client or httpx.Client(timeout=10.0)

    @staticmethod
    def normalize_symbol(symbol: str) -> str:
        normalized = symbol.strip().upper()
        if not _SYMBOL_PATTERN.match(normalized):
            raise AppError(
                ErrorCode.INVALID_SYMBOL,
                f"Invalid symbol format: {symbol!r}. Expected [A-Z0-9]{{5,20}}.",
            )
        return normalized

    @staticmethod
    def _validate_base_url(base_url: str) -> None:
        host = urlparse(base_url).hostname
        if host not in ALLOWED_BYBIT_HOSTS:
            raise ValueError(f"Bybit host not allowed: {host}")

    def fetch_klines(self, symbol: str) -> list[Candle]:
        normalized = self.normalize_symbol(symbol)
        params = {
            "category": self._settings.bybit_category,
            "symbol": normalized,
            "interval": self._settings.kline_interval,
            "limit": str(self._settings.kline_limit),
        }
        url = f"{self._settings.bybit_base_url.rstrip('/')}/v5/market/kline"

        last_error: Exception | None = None
        for attempt in range(3):
            try:
                response = self._client.get(url, params=params)
                if response.status_code in _RETRYABLE_STATUS and attempt < 2:
                    time.sleep(0.5 * (2**attempt))
                    continue
                response.raise_for_status()
                payload = response.json()
                break
            except httpx.HTTPStatusError as exc:
                last_error = exc
                if exc.response.status_code in _RETRYABLE_STATUS and attempt < 2:
                    time.sleep(0.5 * (2**attempt))
                    continue
                raise AppError(
                    ErrorCode.BYBIT_API_ERROR,
                    f"Bybit API HTTP {exc.response.status_code}: {exc.response.text[:200]}",
                ) from exc
            except httpx.RequestError as exc:
                last_error = exc
                if attempt < 2:
                    time.sleep(0.5 * (2**attempt))
                    continue
                raise AppError(
                    ErrorCode.BYBIT_API_ERROR,
                    f"Bybit API request failed: {exc}",
                ) from exc
        else:
            raise AppError(
                ErrorCode.BYBIT_API_ERROR,
                f"Bybit API request failed after retries: {last_error}",
            )

        if payload.get("retCode") != 0:
            ret_msg = payload.get("retMsg", "Unknown error")
            if "symbol" in ret_msg.lower() or payload.get("retCode") == 10001:
                raise AppError(ErrorCode.INVALID_SYMBOL, f"Symbol not found: {normalized}")
            raise AppError(ErrorCode.BYBIT_API_ERROR, f"Bybit API error: {ret_msg}")

        rows = payload.get("result", {}).get("list", [])
        if not rows:
            raise AppError(
                ErrorCode.BYBIT_API_ERROR,
                f"No kline data returned for {normalized}",
            )

        candles = parse_klines_response(rows)
        logger.debug("Fetched %d candles for %s", len(candles), normalized)
        return candles
