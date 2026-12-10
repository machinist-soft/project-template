"""Защита тестовой базы от случайного уничтожения данных.

PG-набор делает разрушительные операции (подготовка схемы, `TRUNCATE` между
тестами). Чтобы по ошибке не снести рабочую базу, разрешаем их только для базы,
имя которой оканчивается на `_test`. Осознанный запуск на другой базе — через
переменную окружения `TEST_POSTGRES_ALLOW_DESTRUCTIVE=1`.
"""

import os

from sqlalchemy.engine import make_url

ALLOW_DESTRUCTIVE_ENV = "TEST_POSTGRES_ALLOW_DESTRUCTIVE"


def ensure_test_database(url: str) -> None:
    """Проверяет, что `url` указывает на тестовую базу (имя оканчивается на `_test`)."""
    try:
        database = make_url(url).database
    except Exception as exc:  # noqa: BLE001 — нужен понятный текст на любой мусор
        raise RuntimeError(
            f"Некорректный TEST_POSTGRES_URL: {url!r}. Ожидается строка вида "
            "postgresql+asyncpg://user@host:5432/db_test"
        ) from exc

    if os.getenv(ALLOW_DESTRUCTIVE_ENV) == "1":
        return

    if not database or not database.endswith("_test"):
        raise RuntimeError(
            "TEST_POSTGRES_URL должен указывать на тестовую базу, имя оканчивается "
            f"на _test (сейчас: {database!r}); для осознанного запуска на другой базе "
            f"задайте {ALLOW_DESTRUCTIVE_ENV}=1"
        )
