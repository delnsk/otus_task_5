# Демонстрация MCP tools (этап 8)

Сценарии выполнены через **Docker** (`docker compose run` + `scripts/run_demo_scenarios.py`).

Дата прогона: **2026-06-23** (UTC). Runtime: `docker`, category: `spot`.

## Сценарии

| # | Запрос агенту | Tool | Статус | Артефакт |
|---|---------------|------|--------|----------|
| 1 | Свечи BTCUSDT spot за 5 минут | `get_klines` | ✅ success | [`scenario_01_get_klines.json`](scenario_01_get_klines.json) |
| 2 | Тренд ETHUSDT | `get_trend` | ✅ success | [`scenario_02_get_trend.json`](scenario_02_get_trend.json) |
| 3 | Хай/лой SOLUSDT за 24ч | `get_24h_extremes` | ✅ success | [`scenario_03_get_24h_extremes.json`](scenario_03_get_24h_extremes.json) |
| 4 | Аномалии объёма BTC | `detect_volume_anomalies` | ✅ success | [`scenario_04_detect_volume_anomalies.json`](scenario_04_detect_volume_anomalies.json) |
| 5 | Полный обзор BTCUSDT | `get_market_overview` | ✅ success | [`scenario_05_get_market_overview.json`](scenario_05_get_market_overview.json) |

Сводка: [`manifest.json`](manifest.json)

## Краткие результаты

| # | Ключевые данные |
|---|-----------------|
| 1 | 500 свечей BTCUSDT, `category: spot`, interval 5m |
| 2 | ETHUSDT тренд: **Боковой** (sideways), confidence high |
| 3 | SOLUSDT 24h high/low + range |
| 4 | BTCUSDT: аномалии объёма за 24h (SMA-21 × 1.5) |
| 5 | BTCUSDT overview: цена ~62429, тренд Боковой, 34 всплеска объёма |

## Повторный прогон

```bash
docker compose build
docker compose run --rm -T --entrypoint python \
  -v "${PWD}/docs/demo:/out" -v "${PWD}/scripts:/scripts" \
  bybit-mcp /scripts/run_demo_scenarios.py /out
```

## Cursor MCP (Docker)

Сервер: `bybit-market` в [`.cursor/mcp.json`](../.cursor/mcp.json).

## Критерии DoD

- [x] 5 tools отвечают с `"category": "spot"`
- [x] `get_market_overview` — один HTTP-запрос на сценарий (агрегация в памяти)
- [x] Логи содержат `tool`, `symbol`, `status`, `duration_ms`
- [x] ≥ 3 артефакта в `docs/demo/` (5 JSON + manifest)
