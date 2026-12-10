"""Смоук на живом PostgreSQL: миграции применяются, alembic_version на месте.

Включается переменной TEST_POSTGRES_URL; без неё тест пропускается.
Пример: TEST_POSTGRES_URL=postgresql+asyncpg://vector@127.0.0.1:5433/vector_test
"""

import asyncio
import os

import asyncpg
import pytest
from alembic import command
from alembic.config import Config

from tests.pg.safety import ensure_test_database

POSTGRES_URL = os.getenv("TEST_POSTGRES_URL", "")

pytestmark = [
    pytest.mark.postgres,
    pytest.mark.skipif(not POSTGRES_URL, reason="TEST_POSTGRES_URL не задан"),
]


def _asyncpg_dsn() -> str:
    """asyncpg не понимает префикс +asyncpg в строке подключения."""
    return POSTGRES_URL.replace("postgresql+asyncpg://", "postgresql://", 1)


async def _version_rows() -> list[str]:
    connection = await asyncpg.connect(_asyncpg_dsn())
    try:
        rows = await connection.fetch("select version_num from alembic_version")
        return [row["version_num"] for row in rows]
    finally:
        await connection.close()


def test_migrations_reach_head(monkeypatch):
    ensure_test_database(POSTGRES_URL)
    from app.core.config import settings

    # env.py берёт строку подключения из настроек приложения, а не из аргументов.
    monkeypatch.setattr(settings, "DATABASE_URL", POSTGRES_URL)

    config = Config("alembic.ini")
    command.upgrade(config, "head")

    versions = asyncio.run(_version_rows())
    assert versions == ["0001"], versions
