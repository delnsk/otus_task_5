# Подтверждение вызовов MCP из IDE (Cursor)

Источник: ручное тестирование в Cursor IDE, журнал [`docs/prompts.md`](../prompts.md), промпты **08–12**.

MCP-сервер: `project-0-otus_task_5-bybit-market` (Docker, `bybit-market` в `.cursor/mcp.json`).

---

## Сценарий 1 — `get_klines`

| Поле | Значение |
|------|----------|
| **Запрос** | «Покажи 5-минутные свечи BTCUSDT spot с Bybit» |
| **Ожидаемый tool** | `get_klines` |
| **Фактический вызов** | `get_klines(symbol=BTCUSDT)` |
| **Журнал** | [Промпт 08](../prompts.md#промпт-08) |
| **JSON-артефакт** | [`scenario_01_get_klines.json`](scenario_01_get_klines.json) |

**Результат агента:** 500 свечей 5m spot, диапазон 2026-06-21 20:30 — 2026-06-23 14:05 UTC. Сводка: high/low, изменение −2.58%, последние 12 свечей OHLCV.

---

## Сценарий 2 — `get_trend`

| Поле | Значение |
|------|----------|
| **Запрос** | «Какой тренд у ETHUSDT?» |
| **Ожидаемый tool** | `get_trend` |
| **Фактический вызов** | `get_trend(symbol=ETHUSDT)` |
| **Журнал** | [Промпт 09](../prompts.md#промпт-09) |
| **JSON-артефакт** | [`scenario_02_get_trend.json`](scenario_02_get_trend.json) |

**Результат агента:** тренд «Боковой» (sideways), confidence high. ZigZag по 499 закрытым 5m свечам; lower_highs=true.

---

## Сценарий 3 — `get_24h_extremes`

| Поле | Значение |
|------|----------|
| **Запрос** | «Хай и лой SOLUSDT за сутки» |
| **Ожидаемый tool** | `get_24h_extremes` |
| **Фактический вызов** | `get_24h_extremes(symbol=SOLUSDT)` |
| **Журнал** | [Промпт 10](../prompts.md#промпт-10) |
| **JSON-артефакт** | [`scenario_03_get_24h_extremes.json`](scenario_03_get_24h_extremes.json) |

**Результат агента:** high 74.69, low 68.16 за 24ч (288 свечей 5m spot). Диапазон 6.53 USDT (+9.58%), last 69.30.

---

## Сценарий 4 — `detect_volume_anomalies`

| Поле | Значение |
|------|----------|
| **Запрос** | «Были ли аномалии объёма на BTC?» |
| **Ожидаемый tool** | `detect_volume_anomalies` |
| **Фактический вызов** | `detect_volume_anomalies(symbol=BTCUSDT)` |
| **Журнал** | [Промпт 11](../prompts.md#промпт-11) |
| **JSON-артефакт** | [`scenario_04_detect_volume_anomalies.json`](scenario_04_detect_volume_anomalies.json) |

**Результат агента:** has_anomalies=true, 34 всплеска за 24ч (SMA(21)×1.5). Крупнейшие: spike 5.11×, 5.10×, 4.73×.

---

## Сценарий 5 — `get_market_overview`

| Поле | Значение |
|------|----------|
| **Запрос** | «Полный обзор рынка BTCUSDT» |
| **Ожидаемый tool** | `get_market_overview` |
| **Фактический вызов** | `get_market_overview(symbol=BTCUSDT)` |
| **Журнал** | [Промпт 12](../prompts.md#промпт-12) |
| **JSON-артефакт** | [`scenario_05_get_market_overview.json`](scenario_05_get_market_overview.json) |

**Результат агента:** цена 62 570.8, −4.22% за 24ч, тренд Боковой (high). 24h high 65 400.9 / low 61 933.5, 34 аномалии объёма. Сводка + tail 20 свечей.

---

## Пример логов сервера

См. [`ide_logs_example.txt`](ide_logs_example.txt) — формат соответствует `handlers.py` (stderr при каждом tool-вызове).
