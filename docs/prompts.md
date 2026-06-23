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

---

# Промпт 07

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc |
| **Context** | docs/source_task.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
проверь текущий проект на соответствие требованиям @docs/source_task.md
```

## Результат

```
Аудит соответствия docs/source_task.md: техническая часть (MCP, 5 tools, JSON, логи, pyproject, .env.example, mcp.json) — выполнена. Пробелы: демо без вызовов из IDE-чата (скриншоты/trace), в README нет 1–2 абзацев про MCP, нет ссылок на код с диапазонами строк и примеров логов, нет пошаговой инструкции «как включить» (2–5 шагов).
```

---

# Промпт 08

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc; MCP: project-0-otus_task_5-bybit-market (`get_klines`) |
| **Context** | empty |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
«Покажи 5-минутные свечи BTCUSDT spot с Bybit»
```

## Результат

```
Вызван MCP tool get_klines(symbol=BTCUSDT): 500 свечей 5m spot, диапазон 2026-06-21 20:30 — 2026-06-23 14:05 UTC. Показаны сводка (high/low, изменение −2.58%) и последние 12 свечей OHLCV.
```

---

# Промпт 09

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc; MCP: project-0-otus_task_5-bybit-market (`get_trend`) |
| **Context** | empty |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Какой тренд у ETHUSDT?
```

## Результат

```
Вызван MCP tool get_trend(symbol=ETHUSDT): тренд «Боковой» (sideways), confidence high. ZigZag по 499 закрытым 5m свечам; lower_highs=true, higher_lows/higher_highs/lower_lows=false.
```

---

# Промпт 10

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc; MCP: project-0-otus_task_5-bybit-market (`get_24h_extremes`) |
| **Context** | empty |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Хай и лой SOLUSDT за сутки
```

## Результат

```
Вызван MCP tool get_24h_extremes(symbol=SOLUSDT): high 74.69, low 68.16 за 24ч (288 свечей 5m spot). Диапазон 6.53 USDT (+9.58%), last 69.30.
```

---

# Промпт 11

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc; MCP: project-0-otus_task_5-bybit-market (`detect_volume_anomalies`) |
| **Context** | empty |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Были ли аномалии объёма на BTC?
```

## Результат

```
Вызван MCP tool detect_volume_anomalies(symbol=BTCUSDT): has_anomalies=true, 34 всплеска за 24ч (SMA(21)×1.5). Крупнейшие: spike 5.11× (~566 BTC), 5.10× (~437 BTC), 4.73× (~122 BTC).
```

---

# Промпт 12

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc; MCP: project-0-otus_task_5-bybit-market (`get_market_overview`) |
| **Context** | empty |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
Полный обзор рынка BTCUSDT
```

## Результат

```
Вызван MCP tool get_market_overview(symbol=BTCUSDT): цена 62 570.8, −4.22% за 24ч, тренд Боковой (high). 24h high 65 400.9 / low 61 933.5, 34 аномалии объёма. Сводка + tail 20 свечей.
```

---

# Промпт 13

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc |
| **Context** | docs/source_task.md, docs/prompts.md (промпты 08–12) |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
поправь все замечания. ручное тестирование выполнено,- отчет можно взять из последних 5и запросов @docs/prompts.md
```

## Результат

```
Закрыты пробелы source_task.md: README — принципы MCP, безопасность, 5 шагов Cursor, ссылки на код с диапазонами строк, примеры логов, демо IDE (промпты 08–12). docs/demo/ide_verification.md, ide_logs_example.txt, обновлён docs/demo/README.md.
```

---

# Промпт 14

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | rules: log-agent-prompts.mdc, architecture.mdc |
| **Context** | docs/source_task.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
проверь еще раз на соответствие требованиям @docs/source_task.md
```

## Результат

```
Повторный аудит: все пункты source_task.md выполнены (✅). Критерии оценки и подтверждения ссылками на код закрыты в README и docs/demo/. Опционально: закоммитить незакоммиченные правки документации; ide_logs_example.txt — реконструкция формата, не raw stderr.
```
