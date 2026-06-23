# Bybit MCP Server (spot)

MCP-сервер для получения и анализа **spot**-данных с биржи Bybit. Предоставляет 5 tools для IDE-агента (Cursor): котировки, тренд (ZigZag), экстремумы 24ч, аномалии объёма и агрегированный обзор рынка.

## Принципы MCP (отчёт OTUS)

**Подключение IDE к серверу.** Cursor запускает MCP-сервер как дочерний процесс и обменивается с ним сообщениями по протоколу MCP через **stdio** (stdin/stdout). Конфигурация в [`.cursor/mcp.json`](.cursor/mcp.json): команда `docker compose run … bybit-mcp` поднимает контейнер, внутри которого выполняется `python -m bybit_mcp`. Агент в чате видит список tools (`list_tools`), выбирает нужный и передаёт аргументы (`call_tool`); сервер возвращает JSON-текст с результатом.

**Что такое tool в этом проекте.** Tool — именованная операция с JSON Schema входных параметров и структурированным JSON-ответом. Каждый tool инкапсулирует один сценарий: загрузка свечей, расчёт тренда, экстремумы 24ч, детекция аномалий объёма или агрегированный обзор. Реализация не выполняет shell-команды и не читает локальные файлы — только HTTPS-запросы к публичному API Bybit (spot).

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

## Безопасность

Tools **не** выполняют произвольные команды ОС и **не** читают файловую систему проекта. Единственный внешний доступ — HTTPS GET к whitelist-хосту `api.bybit.com` (см. `config.py`, `kline_provider.py`). Секреты для market data не требуются; `.env` в `.gitignore`, в репозитории только [`.env.example`](.env.example).

## Быстрый старт (Docker, рекомендуется)

```bash
cp .env.example .env
docker compose build
docker compose up
```

## Подключение MCP в Cursor (5 шагов)

1. Установите [Docker Desktop](https://www.docker.com/products/docker-desktop/) и убедитесь, что `docker compose` работает в терминале.
2. Склонируйте репозиторий и выполните `cp .env.example .env`, затем `docker compose build`.
3. Откройте проект в Cursor — файл [`.cursor/mcp.json`](.cursor/mcp.json) уже содержит сервер `bybit-market`.
4. В Cursor: **Settings → MCP** — включите сервер `bybit-market` (статус должен стать зелёным).
5. В чате агента задайте запрос, например: «Покажи 5-минутные свечи BTCUSDT spot с Bybit» — агент вызовет tool `get_klines`.

Альтернатива без Docker: сервер `bybit-market-local` (`python -m bybit_mcp`, нужен TA-Lib).

## Cursor MCP (конфигурация)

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

## Демонстрация вызовов из IDE

Выполнено **5 запросов** в чате Cursor; все **5** привели к вызову MCP-tool (промпты 08–12 в [`docs/prompts.md`](docs/prompts.md)).

| Запрос | Tool | Подтверждение |
|--------|------|---------------|
| «Покажи 5-минутные свечи BTCUSDT spot с Bybit» | `get_klines` | [Промпт 08](docs/prompts.md#промпт-08), [demo](docs/demo/ide_verification.md#сценарий-1--get_klines) |
| «Какой тренд у ETHUSDT?» | `get_trend` | [Промпт 09](docs/prompts.md#промпт-09) |
| «Хай и лой SOLUSDT за сутки» | `get_24h_extremes` | [Промпт 10](docs/prompts.md#промпт-10) |
| «Были ли аномалии объёма на BTC?» | `detect_volume_anomalies` | [Промпт 11](docs/prompts.md#промпт-11) |
| «Полный обзор рынка BTCUSDT» | `get_market_overview` | [Промпт 12](docs/prompts.md#промпт-12) |

JSON-артефакты: [`docs/demo/`](docs/demo/). Пример логов: [`docs/demo/ide_logs_example.txt`](docs/demo/ide_logs_example.txt).

## Примеры запросов агенту

- «Покажи 5-минутные свечи BTCUSDT spot с Bybit»
- «Какой тренд у ETHUSDT?»
- «Хай и лой SOLUSDT за сутки»
- «Были ли аномалии объёма на BTC?»
- «Полный обзор рынка BTCUSDT»

## JSON-контракт (Tool outputs)

Успех:

```json
{
  "status": "success",
  "tool": "get_klines",
  "symbol": "BTCUSDT",
  "timestamp_utc": "2026-06-23T14:00:00Z",
  "data": { }
}
```

Ошибка:

```json
{
  "status": "error",
  "tool": "get_trend",
  "symbol": "INVALID",
  "error": { "code": "INVALID_SYMBOL", "message": "..." }
}
```

Коды: `INVALID_SYMBOL`, `BYBIT_API_ERROR`, `INSUFFICIENT_DATA`, `CALCULATION_ERROR`.

- Спецификация: [`docs/idea_task.md`](docs/idea_task.md)
- Реализация контракта: [`bybit_mcp/presentation/mcp/responses.py`](bybit_mcp/presentation/mcp/responses.py) **L15–L39**

## Подтверждения ссылками на код (OTUS)

### 1. MCP-сервер: запуск и регистрация tools

| Что | Файл:строки |
|-----|-------------|
| Composition root, DI | `bybit_mcp/presentation/mcp/server.py` **L30–L38** |
| Регистрация 5 tools (`list_tools`) | `bybit_mcp/presentation/mcp/server.py` **L42–L89** |
| Маршрутизация `call_tool` | `bybit_mcp/presentation/mcp/server.py` **L91–L94** |
| Запуск stdio | `bybit_mcp/presentation/mcp/server.py` **L99–L107** |

### 2. Реализация tools, логи, пример вывода

| Tool | Handler (маршрут) | Бизнес-логика | Логирование |
|------|-------------------|---------------|-------------|
| `get_klines` | `handlers.py` **L34–L35** | `kline_service.py` **L16–L32** | `handlers.py` **L57–L63** |
| `get_trend` | `handlers.py` **L36–L38** | `analysis_service.py` **L20–L26** | `handlers.py` **L57–L63** |
| `get_24h_extremes` | `handlers.py` **L39–L41** | `analysis_service.py` **L28–L29** | `handlers.py` **L57–L63** |
| `detect_volume_anomalies` | `handlers.py` **L42–L44** | `analysis_service.py` **L31–L32** | `handlers.py` **L57–L63** |
| `get_market_overview` | `handlers.py` **L45–L50** | `overview_service.py` **L23–L68** | `handlers.py` **L57–L63** |

**Пример лога (success):**

```
[INFO] tool=get_trend symbol=ETHUSDT params={'symbol': 'ETHUSDT'} status=success duration_ms=1156
```

**Пример лога (error):**

```
[ERROR] tool=get_trend symbol=INVALID params={'symbol': 'INVALID'} status=error code=INVALID_SYMBOL duration_ms=1
```

Полный пример: [`docs/demo/ide_logs_example.txt`](docs/demo/ide_logs_example.txt).

### 3. Агент вызывает нужный tool

Пример: запрос «Какой тренд у ETHUSDT?» → ожидается `get_trend` → факт: вызов `get_trend(ETHUSDT)` ([Промпт 09](docs/prompts.md#промпт-09), [ide_verification.md](docs/demo/ide_verification.md#сценарий-2--get_trend)).

### 4. Контракт результатов

| Документ | Строки |
|----------|--------|
| `bybit_mcp/presentation/mcp/responses.py` | **L15–L39** (`success_response`, `error_response`) |
| `README.md` | раздел «JSON-контракт» выше |
| `docs/idea_task.md` | § «Общий контракт ответа tool» |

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
