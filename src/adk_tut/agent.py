"""Simple placeholder agent abstraction.
Replace with real ADK constructs once integrated.
"""
from __future__ import annotations

from typing import Callable, Any
from .config import get_settings
from .tools import TOOLS

class Agent:
    def __init__(self, tools: dict[str, Callable[..., Any]] | None = None):
        self.settings = get_settings()
        self.tools = tools or TOOLS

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
        # Placeholder for LLM reasoning (to integrate real ADK model call)
        return f"[model={self.settings.model_name}] {user_input}"
