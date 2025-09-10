"""Root planning/orchestration agent combining calendar & weather context.

Features:
  * Summarize upcoming events (today or date range)
  * For each outdoor event, fetch weather and warn about rain/high wind
  * Suggest schedule adjustments (earlier/later) if weather adverse

Tools exposed to LLM are thin wrappers delegating to calendar & weather agents' functions.
"""
from __future__ import annotations

from datetime import datetime, timedelta, date
from typing import Dict, List, Tuple

from google.adk.agents import Agent

# Import underlying tool funcs (avoid bringing their Agent objects to avoid recursion)
from calendar_agent.agent import (
    get_events_for_day as _cal_get_events_for_day,
    get_today_events as _cal_get_today_events,
    get_event_details as _cal_get_event_details,
    root_agent as calendar_subagent,
)
from weather_agent.agent import (
    get_weather as _wx_get_weather,
    root_agent as weather_subagent,
)

# --- Subagent Wrapper Layer -------------------------------------------------
# These thin wrappers attach metadata indicating that the underlying work was
# performed by a dedicated subagent (calendar or weather). In a more advanced
# multi-agent orchestration, you might spin up separate runners and stream
# their reasoning. For now we expose deterministic, synchronous delegation.

def calendar_get_events_for_day(day: str) -> Dict:
    """Delegate to calendar subagent's get_events_for_day tool."""
    return {
        "status": "success",
        "via_subagent": calendar_subagent.name,
        "tool": "get_events_for_day",
        "payload": _cal_get_events_for_day(day),
    }


def calendar_get_today_events() -> Dict:
    return {
        "status": "success",
        "via_subagent": calendar_subagent.name,
        "tool": "get_today_events",
        "payload": _cal_get_today_events(),
    }


def calendar_get_event_details(event_id: str) -> Dict:
    return {
        "status": "success",
        "via_subagent": calendar_subagent.name,
        "tool": "get_event_details",
        "payload": _cal_get_event_details(event_id),
    }


def weather_get(city: str) -> Dict:
    return {
        "status": "success",
        "via_subagent": weather_subagent.name,
        "tool": "get_weather",
        "payload": _wx_get_weather(city),
    }


def _extract_outdoor_events(events: List[Dict]) -> List[Dict]:
    return [e for e in events if e.get("environment") == "outdoor"]


def _find_weather_windows(forecast: Dict, start_iso: str, end_iso: str) -> Tuple[float, float]:
    """Return (max_precip_mm, max_wind_kph) during event interval (inclusive).

    If forecast missing, returns (0,0).
    """
    if forecast.get("status") != "success":
        return 0.0, 0.0
    start = datetime.fromisoformat(start_iso)
    end = datetime.fromisoformat(end_iso)
    relevant = [h for h in forecast["forecast_hours"] if start <= datetime.fromisoformat(h["time"]) <= end]
    if not relevant:
        return 0.0, 0.0
    max_precip = max(h["precip_mm"] for h in relevant)
    max_wind = max(h["wind_kph"] for h in relevant)
    return max_precip, max_wind


def prepare_day_plan(day: str = "") -> Dict:
    """Return a preparation plan for the given YYYY-MM-DD or today if blank.

    Output keys:
      status: success|error
      date: target date
      events: list of events with added risk info
      recommendations: textual guidance
    """
    if day.strip():
        cal_wrapper = calendar_get_events_for_day(day.strip())
    else:
        # default to today string for clarity downstream
        today_str = date.today().isoformat()
        cal_wrapper = calendar_get_events_for_day(today_str)
    cal_payload = cal_wrapper["payload"]
    if cal_payload.get("status") != "success":
        return {"status": "error", "error_message": cal_payload.get("error_message", "calendar error")}
    events = cal_payload["events"]
    if not events:
        return {"status": "success", "date": cal_payload["date"], "events": [], "recommendations": "No events."}

    # Group outdoor events by city so we can fetch weather once per city.
    outdoor = _extract_outdoor_events(events)
    city_keys = sorted({e["city"] for e in outdoor if e["city"].lower() != "online"})
    weather_by_city: Dict[str, Dict] = {}
    for city in city_keys:
        wx_wrapper = weather_get(city)
        weather_by_city[city] = wx_wrapper["payload"]

    augmented = []
    rec_lines: List[str] = []
    for ev in events:
        risk = None
        if ev.get("environment") == "outdoor" and ev["city"].lower() != "online":
            w = weather_by_city.get(ev["city"]) or {}
            max_precip, max_wind = _find_weather_windows(w, ev["start_time"], ev["end_time"])
            risk_flags = []
            if max_precip >= 0.5:
                risk_flags.append(f"rain ({max_precip}mm)")
            if max_wind >= 35:
                risk_flags.append(f"wind ({max_wind} kph)")
            if risk_flags:
                # Suggest alternative earlier or later window by naive approach (±1h) if that window lower precip.
                suggestion = None
                if w.get("status") == "success":
                    start_dt = datetime.fromisoformat(ev["start_time"])
                    end_dt = datetime.fromisoformat(ev["end_time"])
                    for offset in (-1, 1):
                        new_start = start_dt + timedelta(hours=offset)
                        new_end = end_dt + timedelta(hours=offset)
                        alt_precip, _ = _find_weather_windows(w, new_start.isoformat(), new_end.isoformat())
                        if alt_precip < max_precip:
                            direction = "earlier" if offset == -1 else "later"
                            suggestion = f"Consider moving {direction} by 1h (precip {alt_precip}mm vs {max_precip}mm)."
                            break
                risk = {
                    "max_precip_mm": max_precip,
                    "max_wind_kph": max_wind,
                    "issues": risk_flags,
                    "suggestion": suggestion,
                }
                rec_lines.append(
                    f"- {ev['name']} ({ev['city']} {ev['start_time'][11:16]}): weather risk -> {', '.join(risk_flags)}" + (f". {suggestion}" if suggestion else "")
                )
        augmented.append({**ev, "risk": risk})

    if not rec_lines:
        rec = "All events look fine weather-wise. Standard preparation: hydrate, plan transit, and allow buffer times."
    else:
        rec = "Weather considerations:\n" + "\n".join(rec_lines)
    return {
        "status": "success",
        "date": cal_payload["date"],
        "events": augmented,
        "recommendations": rec,
        "subagent_calls": {
            "calendar": calendar_subagent.name,
            "weather": weather_subagent.name if city_keys else None,
        },
    }


def prepare_multi_day_plan(days: int = 2) -> Dict:
    """Aggregate plan for today plus N-1 following days (default 2 days: today & tomorrow)."""
    if days < 1 or days > 5:
        return {"status": "error", "error_message": "days must be between 1 and 5"}
    results = []
    date_cursor = datetime.today().date()
    for i in range(days):
        d_str = (date_cursor + timedelta(days=i)).isoformat()
        results.append(prepare_day_plan(d_str))
    return {"status": "success", "range_start": date_cursor.isoformat(), "days": results}


root_agent = Agent(
    name="planner_agent_v1",
    model="gemini-2.5-flash",
    description="Planning orchestrator that combines calendar events with weather to help user prepare and adjust schedule.",
    instruction=(
        "You are a preparation & scheduling assistant. Use the calendar and weather subagents to gather raw data; do not guess. "
        "For a single day, call 'prepare_day_plan'. For multiple days or 'this week', call 'prepare_multi_day_plan'. "
        "Focus on outdoor events: warn about rain (>0.5mm) or strong winds (>35kph) and suggest moving by 1h if a lower-precip window exists. "
        "If user wants raw calendar or weather details beyond the plan, delegate via the appropriate subagent."
        "Always add comment if some ooutdoor events have weather risks. Suggest changes to timing if possible. If not possible tell user to consider gear (umbrella, windbreaker). And tell why it's not possible"
    ),
    tools=[
        # High-level planning tools
        prepare_day_plan,
        prepare_multi_day_plan,
    ],
    sub_agents=[calendar_subagent, weather_subagent],
)

# Public alias
planner_agent = root_agent
