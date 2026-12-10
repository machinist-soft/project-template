"""Смоук-тесты каркаса: живость, главная страница, статика."""


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_index_page(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Главная" in response.text


async def test_static_css_is_served(client):
    response = await client.get("/static/css/style.css")
    assert response.status_code == 200
    assert "--primary" in response.text
