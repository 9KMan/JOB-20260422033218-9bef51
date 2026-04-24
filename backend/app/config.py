from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/support_app"
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    allowed_origins: list[str] = ["*"]

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()