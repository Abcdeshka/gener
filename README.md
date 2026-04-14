# Генератор трафика — диплом

## Структура проекта

```
diploma/
├── server/               # Тестируемая ИС
│   ├── main.py           # FastAPI приложение, роуты
│   ├── db.py             # Async SQLAlchemy engine/session
│   ├── models.py         # ORM-модель Item
│   ├── schemas.py        # Pydantic схемы
│   ├── crud.py           # CRUD-операции
│   ├── nginx.conf        # Nginx reverse proxy конфиг
│   └── requirements.txt
│
└── generator/            # Генератор трафика (основной модуль)
    ├── runner.py         # Точка входа, CLI
    ├── config.py         # Конфигурация теста
    ├── client.py         # Низкоуровневый HTTP-клиент
    ├── scenarios.py      # Сценарии нагрузки
    ├── stats.py          # Расчёт метрик (RPS, P95, P99...)
    ├── requirements.txt
    ├── profiles/
    │   ├── constant.py   # Постоянная нагрузка
    │   ├── ramp.py       # Нарастающая нагрузка
    │   ├── spike.py      # Всплеск нагрузки
    │   └── soak.py       # Длительный тест
    └── reports/
        ├── csv_report.py # Сырые результаты в CSV
        └── json_report.py# Сводный отчёт в JSON
```

## Запуск ИС (сервер)

```bash
cd server
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Nginx: скопировать `nginx.conf` в `/etc/nginx/sites-available/loadtest`,
сделать симлинк в `sites-enabled`, перезапустить nginx.

## Запуск генератора

```bash
cd generator
pip install -r requirements.txt

# Constant: 50 пользователей, 60 сек, смешанный сценарий
python runner.py --profile constant --scenario mixed --concurrency 50 --duration 60

# Ramp: от 5 до 100 пользователей за 60 сек, потом держать 30 сек
python runner.py --profile ramp --scenario crud --start-users 5 --end-users 100 --ramp-duration 60 --hold-duration 30

# Spike: 20 базовых → 200 пиковых → 20 базовых
python runner.py --profile spike --scenario create --base-users 20 --spike-users 200

# Soak: 30 пользователей на 10 минут
python runner.py --profile soak --scenario read_list --concurrency 30 --duration-min 10
```

Результаты сохраняются в `generator/results/`:
- `<profile>_<scenario>_raw.csv` — каждый запрос отдельной строкой
- `<profile>_<scenario>_summary.json` — итоговые метрики

## API эндпоинты ИС

| Метод  | Путь           | Описание                    |
|--------|----------------|-----------------------------|
| GET    | /health        | Проверка доступности        |
| GET    | /stats         | Число записей в БД          |
| POST   | /items         | Создать запись              |
| GET    | /items         | Список записей (limit/offset)|
| GET    | /items/{id}    | Одна запись по id           |
| PUT    | /items/{id}    | Обновить запись             |
| DELETE | /items/{id}    | Удалить запись              |

## Метрики генератора

- **RPS** — запросов в секунду
- **avg / P50 / P95 / P99 latency (мс)** — задержка ответа
- **error_rate** — доля запросов с ошибкой
- **throughput_kb** — суммарный объём принятых данных

Разбивка по сценарию есть в поле `by_scenario` в JSON-отчёте.
