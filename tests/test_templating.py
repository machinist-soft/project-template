"""Тесты общих помощников шаблонов: версия статики, инициалы, склонение, адрес возврата."""

from app.core.templating import asset_v, initials, plural, safe_back_url


def test_initials():
    assert initials("Иван Иванов") == "ИИ"
    assert initials("Пётр") == "П"
    assert initials(None) == "?"
    assert initials("   ") == "?"


def test_plural():
    assert plural(1, "запись", "записи", "записей") == "запись"
    assert plural(2, "запись", "записи", "записей") == "записи"
    assert plural(5, "запись", "записи", "записей") == "записей"
    assert plural(11, "запись", "записи", "записей") == "записей"
    assert plural(21, "запись", "записи", "записей") == "запись"


def test_asset_v_returns_number():
    assert isinstance(asset_v("css/style.css"), int)
    assert asset_v("css/style.css") > 0
    # Несуществующий файл не роняет шаблон.
    assert asset_v("css/missing.css") == 0


def test_safe_back_allows_internal_path():
    assert safe_back_url("/list?page=2") == "/list?page=2"
    assert safe_back_url("/") == "/"


def test_safe_back_rejects_external_and_tricks():
    assert safe_back_url("https://example.com") == "/"
    assert safe_back_url("//example.com") == "/"
    assert safe_back_url("/\\example.com") == "/"
    assert safe_back_url("javascript:alert(1)") == "/"
    assert safe_back_url("") == "/"
    assert safe_back_url(None) == "/"
    # Управляющие символы вырезаются, обход через них не проходит.
    assert safe_back_url("/\t/example.com") == "/"
