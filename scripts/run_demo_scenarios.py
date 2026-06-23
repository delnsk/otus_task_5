"""Run plan demo scenarios via ToolHandlers (same path as MCP tools)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from bybit_mcp.application.analysis_service import AnalysisService
from bybit_mcp.application.kline_service import KlineService
from bybit_mcp.application.overview_service import OverviewService
from bybit_mcp.config import Settings
from bybit_mcp.infrastructure.bybit.kline_provider import BybitKlineProvider
from bybit_mcp.presentation.mcp.handlers import ToolHandlers

OUTPUT_DIR = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/demo")

SCENARIOS = [
    (
        "get_klines",
        {"symbol": "BTCUSDT"},
        "scenario_01_get_klines.json",
        "Свечи BTCUSDT spot за 5 минут",
    ),
    (
        "get_trend",
        {"symbol": "ETHUSDT"},
        "scenario_02_get_trend.json",
        "Тренд ETHUSDT",
    ),
    (
        "get_24h_extremes",
        {"symbol": "SOLUSDT"},
        "scenario_03_get_24h_extremes.json",
        "Хай/лой SOLUSDT за 24ч",
    ),
    (
        "detect_volume_anomalies",
        {"symbol": "BTCUSDT"},
        "scenario_04_detect_volume_anomalies.json",
        "Аномалии объёма BTC",
    ),
    (
        "get_market_overview",
        {"symbol": "BTCUSDT"},
        "scenario_05_get_market_overview.json",
        "Полный обзор BTCUSDT",
    ),
]


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    settings = Settings.from_env()
    provider = BybitKlineProvider(settings)
    kline_service = KlineService(provider, settings)
    analysis_service = AnalysisService(settings)
    overview_service = OverviewService(kline_service, analysis_service, settings)
    handlers = ToolHandlers(kline_service, analysis_service, overview_service, provider)

    manifest: list[dict] = []

    for tool, arguments, filename, description in SCENARIOS:
        print(f"Running {tool} ({description})...", file=sys.stderr)
        raw = handlers.handle(tool, arguments)
        payload = json.loads(raw)
        path = OUTPUT_DIR / filename
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        manifest.append(
            {
                "tool": tool,
                "description": description,
                "arguments": arguments,
                "file": filename,
                "status": payload.get("status"),
            }
        )
        print(f"  -> {path} status={payload.get('status')}", file=sys.stderr)

    (OUTPUT_DIR / "manifest.json").write_text(
        json.dumps(
            {
                "runtime": "docker",
                "category": settings.bybit_category,
                "scenarios": manifest,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Done. {len(SCENARIOS)} scenarios written to {OUTPUT_DIR}", file=sys.stderr)


if __name__ == "__main__":
    main()
