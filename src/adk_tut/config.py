from __future__ import annotations

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    """Runtime configuration loaded from environment / .env file.

    Updated to support Google AI Studio (Gemini) configuration.
    """

    google_api_key: str | None = Field(default=None, alias="GOOGLE_API_KEY")
    model_name: str = Field(default="gemini-1.5-flash", alias="MODEL_NAME")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[arg-type]

BASE_DIR = Path(__file__).resolve().parent.parent
