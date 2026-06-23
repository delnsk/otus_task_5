# Демонстрация MCP tools

Два уровня проверки: **автоматический прогон** (Docker-скрипт) и **ручные вызовы из IDE** (Cursor, промпты 08–12 в [`docs/prompts.md`](../prompts.md)).

---

## 1. Вызовы из IDE (Cursor) — основное подтверждение ДЗ

MCP-сервер: `bybit-market` (Docker), см. [`.cursor/mcp.json`](../../.cursor/mcp.json).

| # | Запрос пользователя в чате | Ожидаемый tool | Фактический вызов MCP | Подтверждение |
|---|---------------------------|----------------|----------------------|---------------|
| 1 | «Покажи 5-минутные свечи BTCUSDT spot с Bybit» | `get_klines` | ✅ `get_klines(BTCUSDT)` | [Промпт 08](../prompts.md#промпт-08), JSON: [`scenario_01_get_klines.json`](scenario_01_get_klines.json) |
| 2 | «Какой тренд у ETHUSDT?» | `get_trend` | ✅ `get_trend(ETHUSDT)` | [Промпт 09](../prompts.md#промпт-09), JSON: [`scenario_02_get_trend.json`](scenario_02_get_trend.json) |
| 3 | «Хай и лой SOLUSDT за сутки» | `get_24h_extremes` | ✅ `get_24h_extremes(SOLUSDT)` | [Промпт 10](../prompts.md#промпт-10), JSON: [`scenario_03_get_24h_extremes.json`](scenario_03_get_24h_extremes.json) |
| 4 | «Были ли аномалии объёма на BTC?» | `detect_volume_anomalies` | ✅ `detect_volume_anomalies(BTCUSDT)` | [Промпт 11](../prompts.md#промпт-11), JSON: [`scenario_04_detect_volume_anomalies.json`](scenario_04_detect_volume_anomalies.json) |
| 5 | «Полный обзор рынка BTCUSDT» | `get_market_overview` | ✅ `get_market_overview(BTCUSDT)` | [Промпт 12](../prompts.md#промпт-12), JSON: [`scenario_05_get_market_overview.json`](scenario_05_get_market_overview.json) |

Подробный отчёт с результатами агента: [`ide_verification.md`](ide_verification.md).  
Пример логов сервера (stderr): [`ide_logs_example.txt`](ide_logs_example.txt).

Все 5 запросов привели к реальному вызову MCP-tool (≥3 требуется по ДЗ).

---

## 2. Автоматический прогон (Docker-скрипт)

Дата: **2026-06-23** (UTC). Скрипт: `scripts/run_demo_scenarios.py`.

```bash
docker compose build
docker compose run --rm -T --entrypoint python \
  -v "${PWD}/docs/demo:/out" -v "${PWD}/scripts:/scripts" \
  bybit-mcp /scripts/run_demo_scenarios.py /out
```

Сводка: [`manifest.json`](manifest.json).

---

## Критерии DoD (`docs/source_task.md`)

- [x] 5 tools, структурированный JSON-ответ
- [x] ≥5 запросов к агенту, ≥3 с вызовом MCP-tool (5/5 из IDE)
- [x] Подтверждение: промпты 08–12 + JSON-артефакты + логи
- [x] `category: spot` в ответах котировок
- [x] Логи: `tool`, `params`, `status`, `duration_ms`
