from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    api_v1_prefix: str = "/api/v1"
    project_name: str = "PerplexiPlay"
    secret_key: str = "change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7
    database_url: str = "sqlite+aiosqlite:///./perplexiplay.db"
    test_database_url: str = "sqlite+aiosqlite:///./perplexiplay_test.db"
    allowed_origins: List[str] = ["*"]
    environment: str = "development"
    # Agent provider API keys (optional)
    openai_api_key: str | None = None
    crewai_api_key: str | None = None

    model_config = SettingsConfigDict(
        env_file=(Path(__file__).resolve().parents[2] / ".env").as_posix(),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
