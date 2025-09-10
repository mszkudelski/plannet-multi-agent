"""Pytest configuration.

Automatically loads environment variables from a local `.env` file so that
live tests (e.g. Gemini connectivity) can find `GOOGLE_API_KEY`.
"""
from __future__ import annotations

from pathlib import Path
from dotenv import load_dotenv


def _load_env():  # pragma: no cover - simple side effect
    # Look for .env in project root
    root = Path(__file__).resolve().parent.parent
    env_file = root / ".env"
    if env_file.exists():
        load_dotenv(env_file)  # do not override existing exported vars


_load_env()