from __future__ import annotations

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    """Runtime configuration loaded from environment / .env file."""

    openai_api_key: str | None = Field(default=None, env="OPENAI_API_KEY")
    model_name: str = Field(default="gpt-4o", env="MODEL_NAME")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[arg-type]

BASE_DIR = Path(__file__).resolve().parent.parent
