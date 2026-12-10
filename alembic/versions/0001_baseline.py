"""baseline: пустая схема

Базовая миграция шаблона: таблиц пока нет, создаётся только alembic_version.
Первые реальные таблицы появятся вместе с моделями — отдельной миграцией
(`alembic revision --autogenerate -m "..."`), её нужно просмотреть глазами.

Revision ID: 0001
Revises:
Create Date: 2026-01-01
"""
from typing import Sequence, Union

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Таблиц нет: шаблон стартует с пустой схемой.
    pass


def downgrade() -> None:
    pass
