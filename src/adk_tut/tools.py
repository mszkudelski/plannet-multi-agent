"""Example tool functions for the agent.
Add real tools here: web search, calculations, file operations, etc.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def utc_time_tool() -> str:
    """Return the current UTC time as ISO string."""
    return datetime.now(timezone.utc).isoformat()


def echo_tool(message: str) -> str:
    """Echo a message back (placeholder for more complex logic)."""
    return message


TOOLS: dict[str, Any] = {
    "utc_time": utc_time_tool,
    "echo": echo_tool,
}
