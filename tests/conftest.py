"""Общая обвязка тестов: изолированная БД в памяти и HTTP-клиент.

Главное правило: тесты НИКОГДА не трогают рабочую базу. Для каждого теста
поднимается отдельный движок SQLite в памяти, а зависимость get_session подменяется.
"""

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_session
from app.main import app


@pytest_asyncio.fixture
async def engine():
    """Отдельный движок SQLite в памяти на каждый тест.

    StaticPool обязателен: без него каждое соединение к :memory: получает свою
    пустую базу, и данные «исчезают» между запросами.
    """
    test_engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )
    async with test_engine.begin() as connection:
        # В тестах схема создаётся из моделей; в приложении её ведут миграции.
        await connection.run_sync(Base.metadata.create_all)
    yield test_engine
    await test_engine.dispose()


@pytest_asyncio.fixture
async def session_factory(engine):
    """Фабрика сессий, привязанная к тестовому движку."""
    return async_sessionmaker(engine, expire_on_commit=False)


@pytest_asyncio.fixture
async def client(session_factory):
    """HTTP-клиент поверх приложения с подменённой зависимостью сессии."""

    async def override_get_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client
    app.dependency_overrides.clear()
