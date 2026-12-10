"""Шаблоны Jinja2: общие фильтры и функции для страниц."""
from __future__ import annotations

from pathlib import Path

from fastapi.templating import Jinja2Templates

# Корень проекта: app/core/templating.py → parents[2] = корень.
BASE_DIR = Path(__file__).resolve().parents[2]
STATIC_DIR = BASE_DIR / "app" / "static"

templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


def asset_v(relative_path: str) -> int:
    """Версия статики по времени изменения файла — сбрасывает кэш браузера.

    Использование в шаблоне: `style.css?v={{ asset_v('css/style.css') }}`.
    """
    path = STATIC_DIR / relative_path
    try:
        return int(path.stat().st_mtime)
    except OSError:
        return 0


def initials(full_name: str | None) -> str:
    """Инициалы для аватара: «Иван Иванов» → «ИИ»."""
    if not full_name:
        return "?"
    parts = [part for part in full_name.split() if part]
    if not parts:
        return "?"
    letters = [parts[0][0]] + ([parts[1][0]] if len(parts) > 1 else [])
    return "".join(letters).upper()


def plural(number: int, one: str, few: str, many: str) -> str:
    """Русское склонение: plural(3, 'цель', 'цели', 'целей') → 'цели'."""
    value = abs(int(number))
    if value % 10 == 1 and value % 100 != 11:
        return one
    if 2 <= value % 10 <= 4 and not 12 <= value % 100 <= 14:
        return few
    return many


def safe_back_url(value: str | None) -> str:
    """Проверяет адрес возврата: только внутренний путь, иначе «/».

    Отсекает внешние адреса (`https://…`), протокол-относительные (`//host`),
    `javascript:` и попытки обойти проверку обратным слэшем или управляющими
    символами. Текст поискового запроса не меняется.
    """
    if not value:
        return "/"
    text = value.replace("\\", "/")
    text = "".join(ch for ch in text if ord(ch) >= 0x20)
    if not text.startswith("/") or text.startswith("//"):
        return "/"
    return text


def page_back_url(request) -> str:
    """Адрес текущей страницы для кнопки «Назад»: путь + непустые query-параметры."""
    query = "&".join(
        f"{key}={value}" for key, value in request.query_params.multi_items() if value.strip()
    )
    return f"{request.url.path}?{query}" if query else request.url.path


templates.env.filters["initials"] = initials
templates.env.filters["plural"] = plural
templates.env.filters["safe_back"] = safe_back_url
templates.env.globals["asset_v"] = asset_v
templates.env.globals["page_back_url"] = page_back_url
