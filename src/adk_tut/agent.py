"""Simple placeholder agent abstraction.
Replace with real ADK constructs once integrated.
"""
from __future__ import annotations

from typing import Callable, Any
from .config import get_settings
from typing import Optional

try:  # lazy optional import
    import google.generativeai as genai  # type: ignore
except ImportError:  # pragma: no cover
    genai = None  # type: ignore
from .tools import TOOLS

class Agent:
    def __init__(self, tools: dict[str, Callable[..., Any]] | None = None):
        self.settings = get_settings()
        self.tools = tools or TOOLS
        self._model: Optional[Any] = None

    def _ensure_model(self):  # pragma: no cover - trivial
        if self._model is None and genai and self.settings.google_api_key:
            genai.configure(api_key=self.settings.google_api_key)
            self._model = genai.GenerativeModel(self.settings.model_name)

    def run(self, user_input: str) -> str:
        """Very naive loop: if user_input starts with tool:NAME call tool with remainder.
        Otherwise echo with model placeholder.
        """
        if user_input.startswith("tool:"):
            try:
                _, spec = user_input.split(":", 1)
                parts = spec.strip().split(maxsplit=1)
                tool_name = parts[0]
                arg = parts[1] if len(parts) > 1 else ""
                tool = self.tools[tool_name]
                if arg:
                    return str(tool(arg))
                return str(tool())
            except Exception as e:  # noqa: BLE001
                return f"Tool error: {e}"
        # Gemini call if configured
        if genai and self.settings.google_api_key:
            try:
                self._ensure_model()
                if self._model:
                    resp = self._model.generate_content(user_input)
                    # Response schema variations; handle text field gracefully
                    if hasattr(resp, "text") and resp.text:
                        return resp.text
                    if hasattr(resp, "candidates"):
                        for c in resp.candidates or []:
                            parts = getattr(c, "content", {}).get("parts", []) if hasattr(c, "content") else []
                            if parts:
                                first = parts[0]
                                if isinstance(first, dict) and "text" in first:
                                    return first["text"]
                    return "<empty model response>"
            except Exception as e:  # noqa: BLE001
                return f"Model error: {e}"
        # Fallback echo behavior
        return f"[echo model={self.settings.model_name}] {user_input}"
