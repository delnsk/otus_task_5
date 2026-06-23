# Журнал промптов

# Промпт 01

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts.mdc |
| **Context** | docs/source_task.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Представь что крутой трейдер и программист, проанализируй дополни и оформи требования, запиши их в файл docs/idea_task.md

Требования:
Идея mcp сервера: запрашивает и выдает рыночные данные по криптовалютным парам, доступные инструменты:

1. Запрос котировок инструмента передаваемого в параметрах (торговая пара, например BTCUSDT). Возвращает в json формате котировки с биржи bybit.com через rest api (500 последних 5 минутных свечей выбранного инструмента)

2. Определение тренда инструмента передаваемого в параметрах (торговая пара, например BTCUSDT). Выдает результат Восходящий/Нисходящий/Боковой на основе последовательного сравнением вершин (максимумов) и впадин (минимумов) , которые показывает индикатор zig-zag (индикатор из библиотеки talib, данные котировок запрашиваются как в предыдущем инструменте)

3. Определение максимума и минимума инструмента передаваемого в параметрах за последние сутки и 24 за часа (торговая пара, например BTCUSDT). Определение происходит на основе полученных данных котировок как в 1 инструменте

4. Детектор аномальных объемов инструмента передаваемого в параметрах (торговая пара, например BTCUSDT). Возвращает есть ли аномальные объемы за последние сутки или нет. Аномальные объемы расчитываются как всплеск объема свечи на 50% превышающий SMA (индикатор из библиотеки talib) за последние 21 свечу (свечи запрашиваются аналогично предыдущим инструментам)
```

## Результат

```
Создан docs/idea_task.md: полная спецификация MCP-сервера Bybit с 4 tools (get_klines, get_trend, get_24h_extremes, detect_volume_anomalies). Дополнены архитектура, контракты JSON, константы расчётов (288 свечей/24ч, SMA-21, порог 1.5×), алгоритмы ZigZag/тренда/объёмов, интеграция с ДЗ OTUS, риски (TA-Lib без ZigZag), DoD и структура проекта.
```

---

# Промпт 02

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts.mdc |
| **Context** | docs/idea_task.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
добавь еще один инструмент - комплексный ответ по всем 4 ранее описаным инструментам. выдает сразу развернутый ответ по вышеописанным инструментам
```

## Результат

```
В docs/idea_task.md добавлен инструмент 5 — get_market_overview: один запрос к Bybit, агрегация quote/trend/extremes_24h/volume_anomalies, поле summary, опции include_candles и candles_tail, частичный успех с warnings. Обновлены архитектура, DoD, сценарии проверки, структура проекта (overview.py), счётчик tools (5).
```

---

# Промпт 03

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts.mdc |
| **Context** | docs/prompts.md, docs/idea_task.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Проанализируй @docs/prompts.md составь пошаговый план реализации, идея реализации MCP сервера описана в документе @docs/idea_task.md. Если есть вопросы для уточнения - спроси. После чего запиши план в docs/plan.md
```

## Результат

```
Проанализированы prompts.md (2 промпта: спецификация 4 tools + get_market_overview), idea_task.md и source_task.md. Создан docs/plan.md: 8 этапов (0–7) от инициализации проекта до демо ДЗ, слои data/analytics/overview/MCP, 5 tools, тесты, README, DoD-чеклист, оценка 13–19 ч. Зафиксированы допущения (Python, httpx, stdio) и 5 вопросов для уточнения перед кодированием.
```

---

# Промпт 04

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts.mdc, skill: create-rule |
| **Context** | docs/plan.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
1. pip + pyproject.toml
2. отложить
3. да- исключить
4. опиши отдельно файл с архитектурой и что бы агент всегда смотрел в него (можно создать правило для агента)
5. только для spot рынка
6. так же добавь требование по деплою- должен собираться докер контейнер и подниматься через docker compose up
7. архитектура должна отвечать SOLID принципам
```

## Результат

```
Обновлён docs/plan.md (9 этапов 0–8): pip+pyproject.toml, spot-only, exclude_incomplete в v1, Docker+compose, SOLID-слои. Создан docs/architecture.md (слои, SOLID mapping, for_analysis, Docker, структура каталогов). Создано правило .cursor/rules/architecture.mdc (alwaysApply: true). Кэш отложен. Оценка 17–23 ч.
```

---

# Промпт 05

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc |
| **Context** | docs/plan.md, docs/architecture.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
шаг за шагом выполни @docs/plan.md , если нужна ручная проверка или какие то дополнительные вопросы - сообщи
```

## Результат

```
Реализован MCP-сервер bybit_mcp с нуля (этапы 0–7): SOLID-слои, 5 tools, Bybit spot API, ZigZag/тренд/extremes/volume, Docker, 15 unit-тестов (pytest OK), README/.env.example/.cursor/mcp.json. Docker build OK, live API 500 свечей. Этап 8 (демо в Cursor) — ручная проверка: docs/demo/README.md.
```

---

# Промпт 06

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc |
| **Context** | docs/plan.md, docs/demo/ |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
1- одним коммитом
2- выполни сценарии и запиши результаты
3- docker
```

## Результат

```
Один git-коммит: полная реализация bybit_mcp. Демо 5 сценариев через Docker (scripts/run_demo_scenarios.py) — JSON в docs/demo/, manifest.json, README обновлён. Все status=success, category=spot.
```
