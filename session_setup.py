"""Example script to set up a session and runner for the weather agent.

Run:
  python session_setup.py
"""
from __future__ import annotations

import asyncio

from weather_agent.agent import root_agent
import os

# Load environment variables from a local .env file if present
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass  # dotenv optional

# ADK imports
try:
    from google.adk.sessions import InMemorySessionService
    from google.adk.runners import Runner
except ImportError as e:  # Fallback / helpful message
    raise SystemExit(
        (
            "Failed to import ADK components. Make sure the required ADK package is installed.\n"
            f"Original error: {e}"
        )
    )

# --- Session Management ---
# Key Concept: SessionService stores conversation history & state.
# InMemorySessionService is simple, non-persistent storage for this tutorial.
session_service = InMemorySessionService()

# Define constants for identifying the interaction context
APP_NAME = "weather_tutorial_app"
USER_ID = "user_1"
SESSION_ID = "session_001"  # Using a fixed ID for simplicity


async def main() -> None:
    # Create the specific session where the conversation will happen
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )
    print(f"Session created: App='{APP_NAME}', User='{USER_ID}', Session='{SESSION_ID}'")

    # --- Runner ---
    # Key Concept: Runner orchestrates the agent execution loop.
    runner = Runner(
        agent=root_agent,  # The agent we want to run
        app_name=APP_NAME,  # Associates runs with our app
        session_service=session_service,  # Uses our session manager
    )
    print(f"Runner created for agent '{runner.agent.name}'.")

    # Optional: run a single sample interaction
    # Warn if API key missing (will cause model call failure)
    if not os.getenv("GOOGLE_API_KEY"):
        print("[Warning] GOOGLE_API_KEY not set. The model call will fail; tools still usable.")

    user_prompt = "What's the weather in London?"
    print(f"\n[User] {user_prompt}")

    # Attempt a real model run; if credentials error occurs, fall back to direct tool call.
    try:
        from google.genai import types  # Imported lazily to keep top import minimal
        new_message = types.Content(
            parts=[types.Part.from_text(text=user_prompt)],
            role="user",
        )
        got_text = False
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=new_message,
        ):
            etype = getattr(event, "type", None) or event.__class__.__name__
            # Generic Event holds a 'content' attribute with model reply parts
            if hasattr(event, "content") and getattr(event, "content"):
                content = getattr(event, "content")
                # Try to extract first text part
                parts = getattr(content, "parts", []) or []
                for p in parts:
                    txt = getattr(p, "text", None)
                    if txt:
                        print("[Agent]", txt.strip())
                        got_text = True
                        break
            if got_text:
                break
        if not got_text:
            print("[Info] No model text content received before stream end.")
    except Exception as exc:  # noqa: BLE001
        # Simple heuristic: if it's an auth / key issue, use offline fallback
        msg = str(exc).lower()
        if "api key" in msg or "permission" in msg or "unauthorized" in msg:
            print("[Info] Falling back to offline tool-only mode (no model call).")
            # Directly invoke the weather tool imported via agent.
            from weather_agent.agent import get_weather
            city = "London"
            tool_result = get_weather(city)
            if tool_result["status"] == "success":
                print("[Agent][offline]", tool_result["report"])
            else:
                print("[Agent][offline]", tool_result["error_message"])
        else:
            print(f"(Skipping sample run due to unexpected error: {exc})")


if __name__ == "__main__":
    asyncio.run(main())
