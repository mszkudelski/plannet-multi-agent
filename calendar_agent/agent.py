"""ADK CLI compatible calendar agent (mock data).

Provides tools to:
  * get_events_for_day(date: YYYY-MM-DD)
  * get_today_events()
  * get_event_details(event_id)

Returned event fields:
  id, name, start_time (ISO8601), end_time (ISO8601), city, duration_minutes

All data is in-memory mock data (no external calendar integration).
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Dict, Any
from google.adk.agents import Agent

# Import separated mock data
from .mock_data import EVENTS as _EVENTS, TODAY as _TODAY


def _serialize_event(ev) -> Dict[str, Any]:
    duration = int((ev["end_time"] - ev["start_time"]).total_seconds() // 60)
    return {
        "id": ev["id"],
        "name": ev["name"],
        "start_time": ev["start_time"].isoformat(),
        "end_time": ev["end_time"].isoformat(),
        "city": ev["city"],
        "environment": ev.get("environment", "indoor"),
        "duration_minutes": duration,
    }


def get_events_for_day(day: str) -> Dict:
    """Return all events for the given day (YYYY-MM-DD).

    Success: { status: 'success', date: str, events: [event_dict, ...] }
    Error: { status: 'error', error_message: str }
    """
    try:
        target_date = datetime.strptime(day, "%Y-%m-%d").date()
    except ValueError:
        return {"status": "error", "error_message": "Date must be in format YYYY-MM-DD."}

    day_events = [e for e in _EVENTS if e["start_time"].date() == target_date]
    return {
        "status": "success",
        "date": target_date.isoformat(),
        "events": [_serialize_event(e) for e in sorted(day_events, key=lambda x: x["start_time"])],
    }


def get_today_events() -> Dict:
    """Convenience wrapper for today's events."""
    return get_events_for_day(_TODAY.isoformat())


def get_event_details(event_id: str) -> Dict:
    """Return details for a single event by id."""
    ev = next((e for e in _EVENTS if e["id"] == event_id), None)
    if not ev:
        return {"status": "error", "error_message": f"No event found with id '{event_id}'."}
    return {"status": "success", "event": _serialize_event(ev)}


root_agent = Agent(
    name="calendar_agent_v1",
    model="gemini-2.5-flash",
    description="Mock calendar agent: list today's events, events for a date, or details for an event.",
    instruction=(
        "You are a helpful calendar assistant over a fixed mock dataset. "
        "When the user asks about today's schedule, call 'get_today_events'. "
        "When they ask about a specific date, extract a YYYY-MM-DD and call 'get_events_for_day'. "
        "For details of a specific event, use 'get_event_details' with the id you previously showed. "
        "Always summarize events chronologically with: time range, name, city. If no events, say so politely."
    ),
    tools=[get_events_for_day, get_today_events, get_event_details],
)

# Alias similar to weather agent pattern
calendar_agent = root_agent
