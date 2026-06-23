# Bybit MCP Server (spot)

MCP-сервер для получения и анализа **spot**-данных с биржи Bybit. Предоставляет 5 tools для IDE-агента (Cursor): котировки, тренд (ZigZag), экстремумы 24ч, аномалии объёма и агрегированный обзор рынка.

## Возможности

| Tool | Описание |
|------|----------|
| `get_klines` | OHLCV свечи (500 × 5m) |
| `get_trend` | Тренд: Восходящий / Нисходящий / Боковой (собственный ZigZag) |
| `get_24h_extremes` | High/low за последние 24 часа |
| `detect_volume_anomalies` | Всплески объёма > SMA(21) × 1.5 |
| `get_market_overview` | Полный срез за **один** HTTP-запрос |

Рынок: **только spot** (`BYBIT_CATEGORY=spot`). В ответах: `"category": "spot"`.

Аналитика (тренд, ZigZag, SMA) использует **закрытые свечи** — последняя незакрытая исключается (`for_analysis()`).

> **ZigZag:** TA-Lib не содержит ZigZag — реализован собственный модуль (`infrastructure/analytics/zigzag.py`). TA-Lib используется только для SMA объёма.

## Быстрый старт (Docker, рекомендуется)

```bash
cp .env.example .env
docker compose build
docker compose up
```

Подключение в Cursor — см. [`.cursor/mcp.json`](.cursor/mcp.json) (вариант `bybit-market` через Docker).

## Локальная установка

Требования: Python ≥ 3.10, [TA-Lib](https://github.com/TA-Lib/ta-lib-python) (нативная библиотека).

```bash
cp .env.example .env
pip install -e ".[dev]"
python -m bybit_mcp
```

На Windows установка TA-Lib может потребовать предсобранный wheel или WSL; **основной путь — Docker**.

## Cursor MCP

**Docker** (рекомендуется):

```json
{
  "mcpServers": {
    "bybit-market": {
      "command": "docker",
      "args": ["compose", "-f", "docker-compose.yml", "run", "--rm", "-T", "bybit-mcp"],
      "cwd": "${workspaceFolder}"
    }
  }
}
```

**Локально:**

```json
{
  "mcpServers": {
    "bybit-market-local": {
      "command": "python",
      "args": ["-m", "bybit_mcp"],
      "cwd": "${workspaceFolder}"
    }
  }
}
```

## Примеры запросов агенту

- «Покажи 5-минутные свечи BTCUSDT spot с Bybit»
- «Какой тренд у ETHUSDT?»
- «Хай и лой SOLUSDT за сутки»
- «Были ли аномалии объёма на BTC?»
- «Полный обзор рынка BTCUSDT»

## JSON-контракт

Успех: `{ "status": "success", "tool", "symbol", "timestamp_utc", "data" }`  
Ошибка: `{ "status": "error", "error": { "code", "message" } }`

Коды: `INVALID_SYMBOL`, `BYBIT_API_ERROR`, `INSUFFICIENT_DATA`, `CALCULATION_ERROR`.

Подробнее: [`docs/idea_task.md`](docs/idea_task.md), реализация: [`bybit_mcp/presentation/mcp/responses.py`](bybit_mcp/presentation/mcp/responses.py).

## Архитектура

Clean Architecture / SOLID: `domain` → `application` → `infrastructure` / `presentation`.

См. [`docs/architecture.md`](docs/architecture.md).

## Ключевые модули

| Модуль | Путь |
|--------|------|
| Domain models | [`bybit_mcp/domain/models.py`](bybit_mcp/domain/models.py) |
| Bybit client | [`bybit_mcp/infrastructure/bybit/kline_provider.py`](bybit_mcp/infrastructure/bybit/kline_provider.py) |
| ZigZag / тренд | [`bybit_mcp/infrastructure/analytics/`](bybit_mcp/infrastructure/analytics/) |
| MCP server | [`bybit_mcp/presentation/mcp/server.py`](bybit_mcp/presentation/mcp/server.py) |

## Тесты

```bash
pip install -e ".[dev]"
pytest
```

Тесты работают **без сети** (фикстуры + `FakeKlineProvider`).

## Переменные окружения

| Переменная | По умолчанию |
|------------|--------------|
| `BYBIT_BASE_URL` | `https://api.bybit.com` |
| `BYBIT_CATEGORY` | `spot` |
| `KLINE_INTERVAL` | `5` |
| `KLINE_LIMIT` | `500` |
| `LOG_LEVEL` | `INFO` |
| `EXCLUDE_INCOMPLETE_CANDLE` | `true` |

## Лицензия

Учебный проект OTUS.
