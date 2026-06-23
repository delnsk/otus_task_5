# Архитектура MCP-сервера Bybit Market Data

> **Источник истины** по структуре, слоям, зависимостям и принципам SOLID.  
> Перед изменением кода, добавлением модулей или tools — сверяйся с этим документом.

---

## 1. Контекст системы

```
┌─────────────┐   stdio/MCP    ┌──────────────────┐   HTTPS GET    ┌──────────────┐
│  IDE Agent  │ ◄────────────► │  bybit_mcp       │ ◄────────────► │  Bybit API   │
│  (Cursor)   │                │  (MCP Server)    │                │  spot klines │
└─────────────┘                └──────────────────┘                └──────────────┘
                                        │
                                        ▼
                               analytics (talib, ZigZag)
```

| Параметр | Значение |
|----------|----------|
| Рынок | **только spot** (`BYBIT_CATEGORY=spot`) |
| API | `GET /v5/market/kline` |
| Транспорт MCP | `stdio` |
| Деплой | Docker-образ + `docker compose up` |
| Зависимости | `pip` + `pyproject.toml` |

---

## 2. Слои и направление зависимостей

Зависимости направлены **внутрь** (Clean Architecture / DIP):

```
presentation (mcp)
       ↓
application (services)
       ↓
domain (models, ports, exceptions)
       ↑
infrastructure (bybit, analytics)
```

| Слой | Каталог | Ответственность |
|------|---------|-----------------|
| **Domain** | `bybit_mcp/domain/` | Сущности, контракты (Protocol), доменные исключения — **без** HTTP и MCP |
| **Application** | `bybit_mcp/application/` | Сценарии use-case: загрузка свечей, расчёт тренда, сбор overview |
| **Infrastructure** | `bybit_mcp/infrastructure/` | Bybit HTTP-клиент, ZigZag, talib, фильтрация свечей |
| **Presentation** | `bybit_mcp/presentation/` | MCP server, регистрация tools, логирование вызовов, JSON-ответы |

**Правило:** `domain` не импортирует `infrastructure` и `presentation`.  
`application` зависит только от `domain` (ports).  
`infrastructure` реализует ports из `domain`.  
`presentation` вызывает `application`.

---

## 3. SOLID — mapping по модулям

### S — Single Responsibility

Каждый модуль — одна причина для изменения:

| Модуль | Единственная ответственность |
|--------|------------------------------|
| `domain/models.py` | Структуры данных (`Candle`, `Pivot`, `ToolResponse`) |
| `domain/exceptions.py` | Коды и типы ошибок |
| `domain/ports/kline_provider.py` | Контракт получения свечей |
| `infrastructure/bybit/kline_provider.py` | HTTP-запросы к Bybit, парсинг, retry |
| `infrastructure/analytics/candle_window.py` | Окна 24h, **исключение незакрытой свечи** |
| `infrastructure/analytics/zigzag.py` | Построение pivot-точек |
| `infrastructure/analytics/trend.py` | Классификация тренда |
| `infrastructure/analytics/extremes.py` | High/low за 24h |
| `infrastructure/analytics/volume.py` | SMA + детекция аномалий (talib) |
| `application/kline_service.py` | Use-case: получить котировки |
| `application/analysis_service.py` | Use-case: тренд / экстремумы / объёмы |
| `application/overview_service.py` | Use-case: агрегированный срез |
| `presentation/mcp/server.py` | Запуск MCP, регистрация tools |
| `presentation/mcp/handlers.py` | Маппинг tool → service, логи, тайминг |
| `presentation/mcp/responses.py` | Сериализация `success` / `error` JSON |
| `config.py` | Чтение env и констант |

### O — Open/Closed

- Новый индикатор → новый файл в `infrastructure/analytics/`, подключение в `analysis_service` без изменения MCP-handlers.
- Новый tool → новый handler + регистрация в `server.py`; существующие services не ломаются.
- Кэш свечей (фаза 2) → обёртка `CachingKlineProvider` реализует тот же `KlineProvider` port.

### L — Liskov Substitution

- Любая реализация `KlineProvider` (Bybit, mock, cache-decorator) взаимозаменяема в services.
- Тесты используют `FakeKlineProvider` с тем же контрактом.

### I — Interface Segregation

- `KlineProvider` — только `fetch_klines(symbol) -> list[Candle]`.
- Аналитические функции — отдельные чистые функции / мелкие Protocol при необходимости; **не** один «бог-интерфейс» `MarketAnalyzer`.

### D — Dependency Inversion

- `application` зависит от `KlineProvider` (port), не от `httpx`.
- `server.py` собирает граф зависимостей (composition root): `BybitKlineProvider` → services → handlers.

---

## 4. Структура каталогов

```
bybit_mcp/
  __init__.py
  __main__.py              # python -m bybit_mcp
  config.py
  domain/
    __init__.py
    models.py
    exceptions.py
    ports/
      __init__.py
      kline_provider.py
  application/
    __init__.py
    kline_service.py
    analysis_service.py
    overview_service.py
  infrastructure/
    __init__.py
    bybit/
      __init__.py
      kline_provider.py
      parser.py
    analytics/
      __init__.py
      candle_window.py
      zigzag.py
      trend.py
      extremes.py
      volume.py
  presentation/
    __init__.py
    mcp/
      __init__.py
      server.py
      handlers.py
      responses.py
      logging_setup.py
tests/
  unit/
  fixtures/
docs/
  architecture.md          # этот файл
  plan.md
docker/
  Dockerfile               # или Dockerfile в корне
docker-compose.yml
pyproject.toml
.env.example
README.md
```

---

## 5. Ключевые политики данных

### 5.1. Spot-only

- `BYBIT_CATEGORY=spot` — единственная поддерживаемая категория.
- Символы spot: `BTCUSDT`, `ETHUSDT` и т.д.
- В JSON-ответах: `"category": "spot"`.

### 5.2. Исключение незакрытой свечи

Последняя свеча в выборке может быть **незакрытой** (текущий 5m-бар).  
Для расчётов **тренда**, **SMA объёма** и **ZigZag** используется `candle_window.for_analysis(candles)`:

```python
def for_analysis(candles: list[Candle]) -> list[Candle]:
    """Все свечи кроме последней (незакрытой)."""
    if len(candles) <= 1:
        return []
    return candles[:-1]
```

- `get_klines` — возвращает **все** свечи, включая незакрытую (рыночный снимок).
- `get_24h_extremes` — окно 24h по **закрытым** свечам; `last_price` = close предпоследней или последней закрытой.
- В метаданных аналитики: `"exclude_incomplete": true`.

### 5.3. Кэш (отложено)

In-memory TTL-кэш **не входит в v1**. При добавлении — только через decorator над `KlineProvider`.

---

## 6. MCP Tools (presentation)

| Tool | Service | Примечание |
|------|---------|------------|
| `get_klines` | `KlineService` | Полный массив свечей |
| `get_trend` | `AnalysisService.trend` | `for_analysis()` |
| `get_24h_extremes` | `AnalysisService.extremes` | 24h окно |
| `detect_volume_anomalies` | `AnalysisService.volume` | talib SMA-21 |
| `get_market_overview` | `OverviewService` | 1× fetch, все секции |

Контракт ответа: `{status, tool, symbol, timestamp_utc, data|error}` — см. `presentation/mcp/responses.py`.

---

## 7. Docker-деплой

```
docker compose build   # сборка образа (Python + TA-Lib)
docker compose up      # запуск сервиса bybit-mcp
```

### 7.1. Dockerfile (мультистейдж)

1. **builder** — установка системных зависимостей TA-Lib, `pip install`.
2. **runtime** — slim-образ, копия venv/site-packages, non-root user.

### 7.2. docker-compose.yml

```yaml
services:
  bybit-mcp:
    build: .
    stdin_open: true   # stdio для MCP
    tty: true
    env_file: .env
    environment:
      BYBIT_CATEGORY: spot
```

### 7.3. Подключение из Cursor (через Docker)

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

Локальный запуск (`python -m bybit_mcp`) остаётся для разработки.

---

## 8. Composition root

Сборка зависимостей — **только** в `presentation/mcp/server.py` (или `bybit_mcp/container.py`):

```python
provider = BybitKlineProvider(config)
kline_service = KlineService(provider)
analysis_service = AnalysisService()
overview_service = OverviewService(kline_service, analysis_service)
handlers = ToolHandlers(kline_service, analysis_service, overview_service)
```

Тесты подставляют `FakeKlineProvider` без изменения services.

---

## 9. Логирование

- stderr, формат: `tool`, `symbol`, `params`, `status`, `duration_ms`.
- Реализация: `presentation/mcp/logging_setup.py`.
- Без секретов и полных тел ответов API.

---

## 10. Расширение (чеклист)

Перед добавлением функциональности:

- [ ] Определён слой (domain / application / infrastructure / presentation)
- [ ] Соблюдён SRP — новый модуль или расширение существующего?
- [ ] Зависимости направлены внутрь (DIP)
- [ ] Spot-only не нарушен
- [ ] Аналитика использует `for_analysis()` где нужно
- [ ] Обновлены `docs/architecture.md` и тесты

---

## 11. Связанные документы

| Документ | Содержание |
|----------|------------|
| `docs/idea_task.md` | Бизнес-требования, алгоритмы, контракты JSON |
| `docs/plan.md` | Пошаговый план реализации |
| `docs/source_task.md` | Критерии ДЗ OTUS |
| `README.md` | Установка, запуск, Docker, Cursor |
