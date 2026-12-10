"""Программное применение миграций Alembic при старте приложения.

Схему ведут миграции, и приложение применяет их само (если включён MIGRATE_ON_STARTUP).
Для PostgreSQL в проде флаг выключают, а `alembic upgrade head` становится шагом деплоя.
"""
import asyncio
from pathlib import Path

from alembic import command
from alembic.config import Config

# Корень проекта: app/core/migrations.py → parents[2] = корень.
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _upgrade_sync() -> None:
    """Синхронное применение миграций до head (вызывается в отдельном потоке)."""
    cfg = Config(str(PROJECT_ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(PROJECT_ROOT / "alembic"))
    # Программный запуск не должен перебивать лог-настройки uvicorn.
    cfg.attributes["configure_logger"] = False
    command.upgrade(cfg, "head")


async def upgrade_to_head() -> None:
    """Применяет миграции в отдельном потоке.

    `alembic/env.py` внутри вызывает asyncio.run(), поэтому запускать его
    напрямую в работающем event loop нельзя — только через asyncio.to_thread.
    """
    await asyncio.to_thread(_upgrade_sync)
