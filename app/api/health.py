from fastapi import APIRouter

router = APIRouter(tags=["service"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Проверка живости приложения: используется мониторингом и healthcheck в Docker."""
    return {"status": "ok"}
