# Проект

> Шаблон проекта. Перед началом работы пройдите `docs/tasks/new-project-checklist.md`
> и замените описание ниже на реальное.

`<Одна фраза: что это за система, для кого и зачем.>`

## Быстрый старт

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env            # впишите SECRET_KEY
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Сервер: http://127.0.0.1:8000 · проверка живости: `/health`
Тесты: `.venv\Scripts\python.exe -m pytest`

**PostgreSQL в Docker:** `docker compose up --build` (приложение + `postgres:16`, строка
подключения подставляется автоматически). **PostgreSQL без Docker:** portable-сборка в `.pg/`,
порт `5433` — подробности в `AGENTS.md`, раздел «Команды».

## Документы

| Файл | Что внутри |
|---|---|
| `AGENTS.md` | правила работы: план→пауза, ветки, параллельные сессии, проверка, коммит |
| `docs/status.md` | где проект сейчас: сделано, сломано, дальше |
| `docs/contract.md` | контракт: модели, API, права, переменные шаблонов, палитра |
| `docs/techdebt.md` | техдолг P0–P3 |
| `DESIGN.md` | дизайн-система: токены, компоненты, правила вёрстки |
| `docs/tasks/` | ТЗ на задачи и чек-листы |

## Структура проекта

```
app/
  main.py              # сборка FastAPI: lifespan, статика, роутеры
  core/                # настройки, БД, миграции, Jinja2-фильтры
  api/                 # JSON-эндпоинты
  services/            # бизнес-логика (появится с первыми моделями)
  models/              # модели SQLAlchemy (появится с первыми таблицами)
  schemas/             # схемы Pydantic (появится вместе с API)
  pages/               # HTML-страницы (Jinja2)
  templates/           # шаблоны
  static/              # css/, js/, img/
alembic/               # миграции; 0001 — пустая baseline
tests/                 # pytest; основная масса на SQLite в памяти
tests/pg/              # набор на живом PostgreSQL, включается TEST_POSTGRES_URL
docs/                  # статус, контракт, техдолг, ТЗ
```

## Тестовый стенд

Пока не настроен. Когда понадобится — `Dockerfile` и `docker-compose.yml` уже в репозитории.
