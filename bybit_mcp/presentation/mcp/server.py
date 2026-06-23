import asyncio
import logging

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from bybit_mcp.application.analysis_service import AnalysisService
from bybit_mcp.application.kline_service import KlineService
from bybit_mcp.application.overview_service import OverviewService
from bybit_mcp.config import Settings
from bybit_mcp.infrastructure.bybit.kline_provider import BybitKlineProvider
from bybit_mcp.presentation.mcp.handlers import ToolHandlers
from bybit_mcp.presentation.mcp.logging_setup import setup_logging

logger = logging.getLogger(__name__)

SYMBOL_SCHEMA = {
    "type": "object",
    "properties": {
        "symbol": {
            "type": "string",
            "description": "Trading pair, e.g. BTCUSDT (spot)",
        },
    },
    "required": ["symbol"],
}


def create_server() -> Server:
    settings = Settings.from_env()
    setup_logging(settings.log_level)

    provider = BybitKlineProvider(settings)
    kline_service = KlineService(provider, settings)
    analysis_service = AnalysisService(settings)
    overview_service = OverviewService(kline_service, analysis_service, settings)
    handlers = ToolHandlers(kline_service, analysis_service, overview_service, provider)

    server = Server("bybit-market")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="get_klines",
                description="Get spot OHLCV klines from Bybit (500 x 5m candles).",
                inputSchema=SYMBOL_SCHEMA,
            ),
            Tool(
                name="get_trend",
                description="Classify trend (uptrend/downtrend/sideways) using ZigZag pivots.",
                inputSchema=SYMBOL_SCHEMA,
            ),
            Tool(
                name="get_24h_extremes",
                description="24h high/low extremes for a spot pair.",
                inputSchema=SYMBOL_SCHEMA,
            ),
            Tool(
                name="detect_volume_anomalies",
                description="Detect volume spikes above SMA(21) x 1.5 in last 24h.",
                inputSchema=SYMBOL_SCHEMA,
            ),
            Tool(
                name="get_market_overview",
                description="Aggregated market snapshot (single HTTP fetch).",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "symbol": {
                            "type": "string",
                            "description": "Trading pair, e.g. BTCUSDT",
                        },
                        "include_candles": {
                            "type": "boolean",
                            "description": "Include full candle array",
                            "default": False,
                        },
                        "candles_tail": {
                            "type": "integer",
                            "description": "Number of tail candles when include_candles=false",
                            "default": 20,
                        },
                    },
                    "required": ["symbol"],
                },
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict | None) -> list[TextContent]:
        result = handlers.handle(name, arguments or {})
        return [TextContent(type="text", text=result)]

    return server


async def run_server() -> None:
    server = create_server()
    logger.info("MCP server starting (Bybit spot market data)")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main() -> None:
    asyncio.run(run_server())


if __name__ == "__main__":
    main()
