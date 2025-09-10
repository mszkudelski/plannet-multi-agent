"""Optional live test for Google Gemini.

Skipped automatically if GOOGLE_API_KEY not set or google-generativeai unavailable.
"""
from __future__ import annotations

import os
import pytest

try:  # pragma: no cover - runtime availability
    import google.generativeai as genai  # type: ignore
except Exception:  # noqa: BLE001
    genai = None  # type: ignore


@pytest.mark.skipif(not os.getenv("GOOGLE_API_KEY"), reason="GOOGLE_API_KEY not set")
@pytest.mark.skipif(genai is None, reason="google-generativeai not installed")
def test_gemini_minimal_roundtrip():
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])  # type: ignore[index]
    model = genai.GenerativeModel(os.getenv("MODEL_NAME", "gemini-1.5-flash"))
    resp = model.generate_content("Return the word PING only.")
    text = getattr(resp, "text", "").strip().upper()
    assert "PING" in text