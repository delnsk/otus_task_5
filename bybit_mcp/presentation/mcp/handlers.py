import logging
import time
from typing import Any

from bybit_mcp.application.analysis_service import AnalysisService
from bybit_mcp.application.kline_service import KlineService
from bybit_mcp.application.overview_service import OverviewService
from bybit_mcp.domain.exceptions import AppError, ErrorCode
from bybit_mcp.infrastructure.bybit.kline_provider import BybitKlineProvider
from bybit_mcp.presentation.mcp.responses import error_response, success_response, to_json_text

logger = logging.getLogger(__name__)


class ToolHandlers:
    def __init__(
        self,
        kline_service: KlineService,
        analysis_service: AnalysisService,
        overview_service: OverviewService,
        provider: BybitKlineProvider,
    ) -> None:
        self._kline_service = kline_service
        self._analysis_service = analysis_service
        self._overview_service = overview_service
        self._provider = provider

    def handle(self, tool: str, arguments: dict[str, Any]) -> str:
        symbol = arguments.get("symbol", "")
        start = time.perf_counter()
        params = dict(arguments)

        try:
            if tool == "get_klines":
                data = self._kline_service.get_klines(symbol)
            elif tool == "get_trend":
                candles = self._provider.fetch_klines(symbol)
                data = self._analysis_service.get_trend(candles)
            elif tool == "get_24h_extremes":
                candles = self._provider.fetch_klines(symbol)
                data = self._analysis_service.get_extremes(candles)
            elif tool == "detect_volume_anomalies":
                candles = self._provider.fetch_klines(symbol)
                data = self._analysis_service.detect_volume_anomalies(candles)
            elif tool == "get_market_overview":
                data = self._overview_service.get_market_overview(
                    symbol,
                    include_candles=bool(arguments.get("include_candles", False)),
                    candles_tail=int(arguments.get("candles_tail", 20)),
                )
            else:
                raise AppError(ErrorCode.CALCULATION_ERROR, f"Unknown tool: {tool}")

            normalized = self._provider.normalize_symbol(symbol)
            payload = success_response(tool, normalized, data)
            duration_ms = int((time.perf_counter() - start) * 1000)
            logger.info(
                "tool=%s symbol=%s params=%s status=success duration_ms=%d",
                tool,
                normalized,
                params,
                duration_ms,
            )
            return to_json_text(payload)

        except AppError as exc:
            duration_ms = int((time.perf_counter() - start) * 1000)
            sym = symbol.upper() if symbol else ""
            try:
                sym = self._provider.normalize_symbol(symbol) if symbol else sym
            except AppError:
                pass
            logger.error(
                "tool=%s symbol=%s params=%s status=error code=%s duration_ms=%d",
                tool,
                sym,
                params,
                exc.code.value,
                duration_ms,
            )
            return to_json_text(error_response(tool, sym or symbol, exc))

        except Exception as exc:
            duration_ms = int((time.perf_counter() - start) * 1000)
            app_error = AppError(ErrorCode.CALCULATION_ERROR, str(exc))
            logger.exception(
                "tool=%s symbol=%s params=%s status=error code=%s duration_ms=%d",
                tool,
                symbol,
                params,
                app_error.code.value,
                duration_ms,
            )
            return to_json_text(error_response(tool, symbol, app_error))
