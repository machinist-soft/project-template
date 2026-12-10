"""HTML-страницы приложения (Jinja2)."""
from fastapi import APIRouter, Request

from app.core.config import settings
from app.core.templating import templates

router = APIRouter(tags=["pages"])


@router.get("/")
async def index(request: Request):
    """Главная страница. Заглушка шаблона — заменить на реальную."""
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "current_user": None,
            "app_name": settings.APP_NAME,
        },
    )
