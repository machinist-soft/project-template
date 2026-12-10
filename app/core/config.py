from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения, читаются из переменных окружения и файла .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Название приложения — для заголовка страниц и логов.
    APP_NAME: str = "Проект"
    # Секретный ключ для подписи токенов/сессий.
    SECRET_KEY: str = "change-me-in-production"
    # Окружение: local (разработка) или production. В проде с ключом-заглушкой
    # приложение не стартует (см. lifespan в app/main.py).
    ENVIRONMENT: str = "local"
    # Строка подключения к БД: SQLite локально и в тестах, PostgreSQL на стенде и в проде.
    DATABASE_URL: str = "sqlite:///./app.db"
    # Применять ли миграции Alembic при старте приложения.
    MIGRATE_ON_STARTUP: bool = True
    # Базовый адрес приложения — для абсолютных ссылок (письма, внешние вызовы).
    APP_BASE_URL: str = "http://127.0.0.1:8000"

    def is_local_environment(self) -> bool:
        """True для локальной разработки и тестов: только там допустимы заглушки."""
        return self.ENVIRONMENT.strip().lower() in ("local", "dev", "development", "test")


settings = Settings()
