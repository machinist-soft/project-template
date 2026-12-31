# Проект

> Одна фраза: что это за система, для кого и зачем. Заменяется при старте проекта —
> см. `docs/tasks/new-project-checklist.md`, шаг 2.

Каркас: FastAPI + SQLAlchemy (async) + Alembic + Jinja2 без сборки, тесты на SQLite
в памяти, PostgreSQL — через `DATABASE_URL`. Бизнес-логики пока нет: `/health` и
страница-заглушка.

## С чего начать

### А. Создаю новый проект из этого шаблона

1. На GitHub — **Use this template → Create a new repository** (или `git clone` и новый remote).
2. Открыть папку нового проекта в OpenCode.
3. Написать сессии: **«пройди чек-лист нового проекта из `docs/tasks/new-project-checklist.md`»**.
   Она заменит название, проверит стек и палитру, подскажет, что осталось.
4. Сделать первый коммит и запушить.

### Б. Проект уже создан, я новый участник

1. Клонировать и запустить — раздел «Первый запуск» ниже.
2. Прочитать три файла по порядку: `AGENTS.md` → `docs/status.md` → `docs/contract.md`.
3. Взять задачу и описать её сессии обычным текстом. Дальше она сама поднимет нужных
   агентов: сначала план на 2–5 пунктов, потом ваше «да», потом код и ревью.

## Первый запуск

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env            # впишите SECRET_KEY (любая строка от 32 символов)
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

**Что должно получиться:**

- http://127.0.0.1:8000 открывается, видна страница «Главная» — значит сервер и шаблоны живы;
- http://127.0.0.1:8000/health отвечает `{"status": "ok"}` — значит приложение и маршруты собраны;
- `.venv\Scripts\python.exe -m pytest` → **8 passed, 1 skipped**. Пропущенный тест — проверка
  PostgreSQL, она включается переменной `TEST_POSTGRES_URL` (см. «PostgreSQL»).

Если не запускается: проверить `python --version` (нужен 3.13+), что `.venv` активирован
или вызывается по пути, и что `.env` создан. Тесты ничего не пишут в рабочую базу.

## Как здесь работают

- Сессия стартует с агентом `orchestrator`: он планирует, раздаёт задачи и следит за процессом.
- Код пишут `backend-dev` и `frontend-dev`, проверяет `qa-reviewer`, крупные задачи
  прорабатывает `analyst` (пишет ТЗ в `docs/tasks/`).
- Правило процесса: **сначала план → ваше подтверждение → работа**. Одно «да» покрывает
  задачу целиком, включая правки по итогам проверки.
- Память проекта — три файла: что сделано (`docs/status.md`), о чём договорились
  (`docs/contract.md`), что отложено (`docs/techdebt.md`). Они подключаются к каждой сессии
  автоматически.
- Ветки: задача — отдельная `feature/…` или `fix/…`, в `master` только проверенный код.

## Что читать (по порядку)

| # | Файл | Когда |
|---|---|---|
| 1 | `AGENTS.md` | один раз при старте: правила, стек, команды, ветки, параллельные сессии |
| 2 | `docs/status.md` | перед каждой задачей: где проект сейчас и что сломано |
| 3 | `docs/contract.md` | перед правкой API или моделей: имена полей, права, переменные шаблонов |
| 4 | `DESIGN.md` | перед вёрсткой: токены, компоненты, правила стиля |
| 5 | `docs/techdebt.md` | когда ищете, что починить, или добавляете отложенное |
| 6 | `docs/tasks/` | чек-лист нового проекта и ТЗ на задачи |

## Частые задачи

| Хочу | Куда смотреть |
|---|---|
| Поменять название проекта | `docs/tasks/new-project-checklist.md`, шаг 2 (`APP_NAME`) |
| Добавить таблицу | модель в `app/models/`, затем `alembic revision --autogenerate` и **просмотр миграции глазами** |
| Добавить эндпоинт | `app/api/`, схема запроса/ответа в `app/schemas/`, тест в `tests/` |
| Добавить страницу | маршрут в `app/pages/routes.py`, шаблон в `app/templates/` (наследовать `base.html`) |
| Поменять палитру | `DESIGN.md` §2 + `:root` в `app/static/css/style.css`, рецепт — `docs/tasks/design-from-getdesign.md` |
| Подключить авторизацию | fastapi-users 15+ (в `requirements.txt` закомментирован), роли — в `docs/contract.md` §3 |
| Перейти на PostgreSQL | раздел «PostgreSQL» ниже |
| Понять, что происходит с задачей | `docs/status.md` и `docs/techdebt.md` |

## PostgreSQL

**В Docker (проще всего):**

```powershell
docker compose up --build
```

Поднимает приложение и `postgres:16`, строку подключения подставляет сам.

**Без Docker** — локально установленный PostgreSQL на порту `5433` (portable-сборку кладут
в папку `.pg/`, она в `.gitignore`), подробности в `AGENTS.md`, раздел «Команды».
Строка подключения:

```
DATABASE_URL=postgresql+asyncpg://vector@127.0.0.1:5433/vector
TEST_POSTGRES_URL=postgresql+asyncpg://vector@127.0.0.1:5433/vector_test
```

`alembic` запускать только с заданным `DATABASE_URL` — иначе `alembic.ini` тихо уводит в SQLite.
PG-тесты откажутся работать, если `TEST_POSTGRES_URL` указывает не на базу `*_test`.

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
docs/                  # статус, контракт, техдолг, ТЗ, нумерация задач (roadmap.yaml)
.opencode/             # агенты, навыки, плагин параллельных сессий
DESIGN.md              # дизайн-система
AGENTS.md              # правила работы
```

## Тестовый стенд

Пока не настроен. Когда понадобится — `Dockerfile` и `docker-compose.yml` уже в репозитории.
