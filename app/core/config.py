from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Telegram
    BOT_TOKEN: str
    WEB_APP_URL: Optional[str] = None

    # Database
    DATABASE_URL: str

    # Redis/Celery
    REDIS_URL: str = "redis://localhost:6379/0"

    # Security
    SECRET_KEY: str
    TMA_SECRET_KEY: str = "WebAppData"

settings = Settings()
