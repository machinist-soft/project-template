import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import app.models as app_models  # noqa: F401 — регистрация моделей в Base.metadata
from app.api import health
from app.core.config import settings
from app.core.database import engine
from app.core.migrations import upgrade_to_head
from app.core.templating import BASE_DIR
from app.pages import routes as pages_routes

logger = logging.getLogger("uvicorn")


@asynccontextmanager
async def lifespan(app: FastAPI):
    is_stub_key = (
        not settings.SECRET_KEY
        or settings.SECRET_KEY in ("change-me-in-production", "change-me-to-a-long-random-string")
        or len(settings.SECRET_KEY) < 32
    )
    if is_stub_key:
        if not settings.is_local_environment():
            raise RuntimeError("SECRET_KEY не задан: в проде это недопустимо")
        logger.warning(
            "SECRET_KEY не задан (используется значение по умолчанию). "
            "Задайте SECRET_KEY в .env перед запуском в проде."
        )
    if settings.MIGRATE_ON_STARTUP:
        try:
            await upgrade_to_head()
        except Exception:
            # Схему не глотаем: приложение должно упасть громко, а не работать
            # на полупустой схеме.
            logger.exception("Не удалось применить миграции БД")
            raise
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)


class CachedStaticFiles(StaticFiles):
    """Статика с явным кэшированием: ссылки в шаблонах содержат версию файла (?v=...)."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers.setdefault("Cache-Control", "public, max-age=31536000")
        return response


# Статика (CSS/JS) — папку наполняет frontend-агент; check_dir=False, чтобы не падать без неё.
app.mount(
    "/static",
    CachedStaticFiles(directory=str(BASE_DIR / "app" / "static"), check_dir=False),
    name="static",
)

# Страницы подключаем раньше API, чтобы /new не перехватывался /{id}.
app.include_router(pages_routes.router)
app.include_router(health.router)
