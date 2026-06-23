# План реализации MCP-сервера Bybit Market Data

План составлен на основе:

- `docs/idea_task.md` — спецификация предметной области и 5 tools;
- `docs/source_task.md` — требования ДЗ OTUS (MCP, логи, интеграция с IDE);
- `docs/prompts.md` — история уточнений;
- `docs/architecture.md` — архитектура, SOLID, Docker (источник истины по структуре).

**Текущее состояние репозитория:** только документация, код отсутствует — реализация с нуля.

---

## Зафиксированные решения

| # | Решение |
|---|---------|
| 1 | Менеджер зависимостей: **`pip` + `pyproject.toml`** |
| 2 | Кэш свечей (TTL 30 с) — **отложен** (фаза 2, decorator над `KlineProvider`) |
| 3 | **Исключать незакрытую свечу** из аналитики (тренд, ZigZag, SMA) — с v1 |
| 4 | Архитектура — **`docs/architecture.md`** + правило агента `.cursor/rules/architecture.mdc` |
| 5 | Рынок: **только spot** (`BYBIT_CATEGORY=spot`) |
| 6 | Деплой: **Docker** + **`docker compose up`** |
| 7 | Код организован по **SOLID** (слои domain / application / infrastructure / presentation) |

Дополнительно:

- Python ≥ 3.10, HTTP-клиент **httpx**, транспорт MCP **stdio**
- Пакет: **`bybit_mcp`**

---

## Обзор этапов

| # | Этап | Результат |
|---|------|-----------|
| 0 | Инициализация + архитектура | Структура SOLID-слоёв, `pyproject.toml`, config, domain |
| 1 | Слой данных (Bybit spot) | `KlineProvider`, парсинг, retry |
| 2 | Слой аналитики | `for_analysis()`, ZigZag, тренд, экстремумы, объёмы |
| 3 | Application services | Kline / Analysis / Overview services |
| 4 | Слой MCP (presentation) | 5 tools, логирование, JSON-ответы |
| 5 | Docker | Dockerfile, docker-compose.yml, проверка `compose up` |
| 6 | Тесты | Unit-тесты на фикстурах, `FakeKlineProvider` |
| 7 | Документация и интеграция | README, `.env.example`, Cursor MCP (local + docker) |
| 8 | Демонстрация ДЗ | 5+ сценариев, артефакты в `docs/demo/` |

---

## Этап 0. Инициализация проекта и архитектурный каркас

### 0.1. Документация и правила

- [x] `docs/architecture.md` — слои, SOLID, spot, Docker, `for_analysis()`
- [x] `.cursor/rules/architecture.mdc` — агент всегда сверяется с архитектурой

### 0.2. Структура каталогов (SOLID)

См. `docs/architecture.md` §4. Кратко:

```
bybit_mcp/
  config.py
  domain/          # models, exceptions, ports
  application/     # services (use-cases)
  infrastructure/  # bybit client, analytics
  presentation/mcp/  # server, handlers, responses
tests/unit/
tests/fixtures/
docker-compose.yml
Dockerfile
```

### 0.3. Зависимости (`pyproject.toml`)

```bash
pip install -e ".[dev]"
```

| Пакет | Назначение |
|-------|------------|
| `mcp` | MCP SDK |
| `httpx` | HTTP Bybit |
| `numpy`, `pandas` | Массивы |
| `TA-Lib` | SMA объёма |
| `python-dotenv` | `.env` |
| `pytest` | Тесты (dev extra) |

### 0.4. Domain layer

**`domain/models.py`:** `Candle`, `Pivot`, типы ответов.  
**`domain/exceptions.py`:** `AppError` с кодами `INVALID_SYMBOL`, `BYBIT_API_ERROR`, `INSUFFICIENT_DATA`, `CALCULATION_ERROR`.  
**`domain/ports/kline_provider.py`:** `Protocol KlineProvider` с методом `fetch_klines(symbol) -> list[Candle]`.

### 0.5. Config (`config.py`)

| Переменная | По умолчанию |
|------------|--------------|
| `BYBIT_BASE_URL` | `https://api.bybit.com` |
| `BYBIT_CATEGORY` | **`spot`** (единственная категория) |
| `KLINE_INTERVAL` | `5` |
| `KLINE_LIMIT` | `500` |
| `LOG_LEVEL` | `INFO` |
| `EXCLUDE_INCOMPLETE_CANDLE` | `true` |

Константы: `CANDLES_PER_24H=288`, `VOLUME_SMA_PERIOD=21`, `VOLUME_SPIKE_RATIO=1.5`, `ZIGZAG_DEPTH=12`, `ZIGZAG_DEVIATION_PCT=0.5`.

**Критерий готовности:** `pip install -e .` OK; импорт слоёв без циклических зависимостей.

---

## Этап 1. Infrastructure — Bybit spot

### 1.1. `infrastructure/bybit/kline_provider.py`

Реализует `KlineProvider`:

1. Нормализация символа (`[A-Z0-9]{5,20}`).
2. `GET /v5/market/kline` с `category=spot`.
3. Таймаут 10 с; retry ×2 при 429/5xx (exponential backoff).
4. Парсинг `result.list[]`, реверс → ascending.
5. Whitelist хоста `api.bybit.com`.

### 1.2. `infrastructure/bybit/parser.py`

Чистая функция парсинга одной свечи (SRP, тестируемость).

### 1.3. Фикстура

`tests/fixtures/btcusdt_spot_klines.json` — ответ Bybit spot или синтетика.

**Критерий готовности:** `fetch_klines("BTCUSDT")` → 500 свечей; unit-тест парсера без сети.

---

## Этап 2. Infrastructure — аналитика

### 2.1. `infrastructure/analytics/candle_window.py`

```python
for_analysis(candles)      # candles[:-1] — без незакрытой
window_24h(candles)        # последние 288 закрытых свечей
last_closed(candles)       # предпоследняя или последняя closed
```

Используется **всеми** аналитическими модулями.

### 2.2. Модули (каждый — SRP)

| Модуль | Функция |
|--------|---------|
| `zigzag.py` | pivot-точки (собственная реализация, не talib) |
| `trend.py` | Восходящий / Нисходящий / Боковой |
| `extremes.py` | high/low за 24h |
| `volume.py` | `talib.SMA(21)`, порог 1.5× |

Вход везде — результат `for_analysis()`, не сырой массив.

### 2.3. Тест `exclude_incomplete`

Убедиться, что последняя (незакрытая) свеча с экстремальным volume **не** попадает в аномалии.

**Критерий готовности:** unit-тесты zigzag, trend, extremes, volume на фикстурах.

---

## Этап 3. Application services

### 3.1. `KlineService`

- `get_klines(symbol)` → полный список свечей (включая незакрытую).

### 3.2. `AnalysisService`

- `get_trend(candles)` / `get_extremes(candles)` / `detect_volume_anomalies(candles)`
- Внутри вызывает `for_analysis()` и модули analytics.
- Не знает про HTTP и MCP.

### 3.3. `OverviewService`

- Один вызов `KlineProvider.fetch_klines`.
- Агрегация: quote + trend + extremes_24h + volume_anomalies + `summary`.
- Partial success → `warnings[]`, секция `null`.

**Критерий готовности:** services тестируются с `FakeKlineProvider` без MCP.

---

## Этап 4. Presentation — MCP

### 4.1. Composition root (`presentation/mcp/server.py`)

Сборка: `BybitKlineProvider` → services → `ToolHandlers` → MCP stdio.

### 4.2. Tools

| Tool | Service |
|------|---------|
| `get_klines` | `KlineService` |
| `get_trend` | `AnalysisService` |
| `get_24h_extremes` | `AnalysisService` |
| `detect_volume_anomalies` | `AnalysisService` |
| `get_market_overview` | `OverviewService` |

### 4.3. `handlers.py` + `responses.py`

- Лог: `tool`, `symbol`, `params`, `status`, `duration_ms`.
- JSON: `{status, tool, symbol, timestamp_utc, data|error}`.
- `category: "spot"` во всех ответах.

**Критерий готовности:** 5 tools в `list_tools`; ручной вызов из Cursor.

---

## Этап 5. Docker-деплой

### 5.1. `Dockerfile`

- Base: `python:3.12-slim`
- Установка системных зависимостей **TA-Lib** (build-essential, wget, compile)
- `pip install` из `pyproject.toml`
- `ENTRYPOINT ["python", "-m", "bybit_mcp"]`
- Non-root user

### 5.2. `docker-compose.yml`

```yaml
services:
  bybit-mcp:
    build: .
    stdin_open: true
    tty: true
    env_file: .env
    environment:
      BYBIT_CATEGORY: spot
```

### 5.3. Проверка

```bash
docker compose build
docker compose up        # сервис стартует, логи MCP-ready
docker compose run --rm bybit-mcp  # одноразовый stdio-запуск
```

### 5.4. Cursor через Docker

Пример в README и `.cursor/mcp.json`:

```json
"command": "docker",
"args": ["compose", "run", "--rm", "-T", "bybit-mcp"]
```

**Критерий готовности:** `docker compose build && docker compose up` — без ошибок; MCP отвечает на tool-вызов.

---

## Этап 6. Тесты

| Файл | Покрытие |
|------|----------|
| `test_parser.py` | Парсинг spot klines |
| `test_candle_window.py` | `for_analysis`, 24h window |
| `test_zigzag.py` | Порядок pivots |
| `test_trend.py` | uptrend / downtrend / sideways |
| `test_extremes.py` | 24h high/low |
| `test_volume.py` | аномалии, exclude incomplete |
| `test_overview.py` | агрегация, partial success |
| `test_handlers.py` | JSON-контракт (опционально) |

`FakeKlineProvider` в `tests/conftest.py` — для DIP / Liskov.

**Критерий готовности:** `pytest` — зелёный, без сети.

---

## Этап 7. Документация и интеграция

### 7.1. `README.md`

1. Описание MCP и tools (требование ДЗ).
2. Установка: local (`pip install -e .`) и **Docker** (`docker compose up`).
3. TA-Lib: local и в Docker.
4. Cursor: local и docker-вариант.
5. Таблица tools, примеры запросов.
6. Контракт JSON — ссылка на `docs/idea_task.md` + `presentation/mcp/responses.py`.
7. Архитектура — ссылка на `docs/architecture.md`.
8. Ссылки на код (требование ДЗ).

### 7.2. `.env.example`

```
BYBIT_BASE_URL=https://api.bybit.com
BYBIT_CATEGORY=spot
KLINE_INTERVAL=5
KLINE_LIMIT=500
LOG_LEVEL=INFO
EXCLUDE_INCOMPLETE_CANDLE=true
```

**Критерий готовности:** onboarding по README ≤ 10 минут (local или Docker).

---

## Этап 8. Демонстрация и DoD

### 8.1. Сценарии (spot-пары)

| # | Запрос | Tool |
|---|--------|------|
| 1 | Свечи BTCUSDT spot за 5 минут | `get_klines` |
| 2 | Тренд ETHUSDT | `get_trend` |
| 3 | Хай/лой SOLUSDT за 24ч | `get_24h_extremes` |
| 4 | Аномалии объёма BTC | `detect_volume_anomalies` |
| 5 | Полный обзор BTCUSDT | `get_market_overview` |

### 8.2. Чеклист DoD

- [ ] 5 tools, JSON Schema, структурированные ответы
- [ ] `get_market_overview` — 1 HTTP-запрос к Bybit
- [ ] Spot-only, `category: spot` в ответах
- [ ] `for_analysis()` в тренде, ZigZag, SMA
- [ ] Логи: tool, params, status, duration
- [ ] `docker compose build && docker compose up` работает
- [ ] Архитектура SOLID, `docs/architecture.md` актуален
- [ ] Правило `.cursor/rules/architecture.mdc` на месте
- [ ] ≥ 3 вызова tool из IDE, артефакты в `docs/demo/`
- [ ] Unit-тесты: тренд + volume + candle_window
- [ ] `.env.example`, без секретов

---

## Порядок коммитов

```
1. [arch]      architecture.md, cursor rule, plan, domain + config
2. [infra]     bybit kline_provider + parser + fixture
3. [analytics] candle_window, zigzag, trend, extremes, volume
4. [app]       kline / analysis / overview services
5. [mcp]       server, handlers, responses, 5 tools
6. [docker]    Dockerfile, docker-compose.yml
7. [tests]     unit tests + FakeKlineProvider
8. [docs]      README, .env.example, mcp.json, demo
```

---

## Риски

| Риск | Митигация |
|------|-----------|
| TA-Lib в Docker | Сборка в Dockerfile; документировать в README |
| TA-Lib на Windows (local dev) | Инструкция; основной путь — Docker |
| ZigZag на шумных данных | Фиксированные параметры + синтетические тесты |
| stdio + Docker в Cursor | `stdin_open`, `tty`, флаг `-T` в compose run |
| Spot vs linear в idea_task.md | **spot** — по решению заказчика; idea_task устарел в части category |

---

## Оценка трудозатрат

| Этап | Часы |
|------|------|
| 0–1 (setup + bybit) | 3–4 |
| 2–3 (analytics + services) | 5–7 |
| 4 (MCP) | 3–4 |
| 5 (Docker) | 2–3 |
| 6–8 (tests + docs + demo) | 4–5 |
| **Итого** | **~17–23 ч** |
