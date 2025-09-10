"""ADK CLI compatible agent module for Step 1 weather lookup.

Defines:
  root_agent: the Agent instance discovered by `adk run weather_agent`.
"""
from __future__ import annotations

from google.adk.agents import Agent
import unicodedata
from datetime import datetime, timedelta
import math
from typing import List, Dict


def _normalize_city_key(city: str) -> str:
    """Normalize a city name to a key: lowercase, strip spaces/diacritics, alnum only."""
    normalized = unicodedata.normalize("NFKD", city.lower())
    return "".join(ch for ch in normalized if ch.isalnum())


def get_weather(city: str) -> dict:
    """Return a mock 72-hour (3-day) hourly forecast for supported Polish cities.

    Supported (case/diacritic-insensitive): Poznań, Warszawa, Kraków.

    Success response keys:
      - status: 'success'
      - city: canonical city name
      - forecast_hours: list[dict] each with
            time (ISO8601 UTC naive), temp_c (float), condition (str), precip_mm (float), wind_kph (int)
      - summary: short textual summary (min/max temps & general conditions)

    Error response keys:
      - status: 'error'
      - error_message
    """
    city_key = _normalize_city_key(city)
    city_meta = {
        "poznan": {"name": "Poznań", "base_temp": 20},
        "warsaw": {"name": "Warszawa", "base_temp": 21.5},
        "krakow": {"name": "Kraków", "base_temp": 22.5},
    }
    if city_key not in city_meta:
        return {
            "status": "error",
            "error_message": f"Sorry, I don't have weather information for '{city}'.",
        }

    meta = city_meta[city_key]
    start = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    hours = []
    conditions_cycle = [
        ("Sunny", 0.0),
        ("Partly cloudy", 0.0),
        ("High cloud", 0.0),
        ("Light rain", 0.6),
        ("Showers", 1.2),
        ("Overcast", 0.0),
    ]
    for h in range(72):
        t = start + timedelta(hours=h)
        # Temperature variation: diurnal + mild trend.
        diurnal = 3.2 * math.sin((2 * math.pi / 24) * (t.hour - 6))  # peak mid-afternoon
        slow = 0.4 * math.sin((2 * math.pi / 72) * h)
        base = meta["base_temp"]
        temp_c = round(base + diurnal + slow, 1)
        cond, precip_base = conditions_cycle[h % len(conditions_cycle)]
        # Slightly reduce precip when temperature higher, never negative.
        precip_mm = max(0.0, round(precip_base - max(0, temp_c - base) * 0.1, 1))
        wind_kph = int(10 + 4 * math.sin((2 * math.pi / 12) * h + (hash(city_key) % 10)))
        hours.append(
            {
                "time": t.isoformat(),
                "temp_c": temp_c,
                "condition": cond,
                "precip_mm": precip_mm,
                "wind_kph": wind_kph,
            }
        )

    # --- Conflict Injection Layer -------------------------------------------------
    # To create deterministic planning conflicts, we force rain during any OUTDOOR
    # calendar events for this city that fall within the 72h forecast horizon.
    # This couples weather -> calendar mock data intentionally for the tutorial.
    try:
        from calendar_agent.agent import _EVENTS as _CAL_EVENTS  # type: ignore
    except Exception:  # pragma: no cover - defensive
        _CAL_EVENTS = []  # type: ignore

    def _outdoor_events_for_city(all_events: List[Dict], city_name: str) -> List[Dict]:
        return [
            e
            for e in all_events
            if e.get("environment") == "outdoor" and e.get("city") == city_name
        ]

    outdoor_evts = _outdoor_events_for_city(_CAL_EVENTS, meta["name"])
    if outdoor_evts:
        # Build quick lookup: for each hour record, if its timestamp lies within any
        # outdoor event window, override its condition/precip/wind to ensure risk.
        for rec in hours:
            t_hour = datetime.fromisoformat(rec["time"])
            for ev in outdoor_evts:
                if ev["start_time"] <= t_hour <= ev["end_time"]:
                    rec["condition"] = "Showers"
                    # Ensure at least moderate rain & a bit higher wind for visibility.
                    rec["precip_mm"] = max(rec["precip_mm"], 2.0)
                    rec["wind_kph"] = max(rec["wind_kph"], 28)
                    break  # One event match is enough.
    temps = [h["temp_c"] for h in hours]
    min_t, max_t = min(temps), max(temps)
    # Simple condition frequency for summary.
    from collections import Counter

    common_cond = Counter(h["condition"] for h in hours).most_common(1)[0][0]
    summary = (
        f"Hourly forecast for {meta['name']} (next 72h): min {min_t}°C, max {max_t}°C. "
        f"Most frequent condition: {common_cond}."
    )
    return {
        "status": "success",
        "city": meta["name"],
        "forecast_hours": hours,
        "summary": summary,
    }


root_agent = Agent(
    name="weather_agent_v1",
    model="gemini-2.5-flash",
    description="Provides a 3-day hourly weather forecast (mock) for selected Polish cities.",
    instruction=(
        "You are a helpful weather forecasting assistant. When the user requests the weather/forecast "
        "for Poznań, Warszawa, or Kraków, call the 'get_weather' tool with the city name. "
        "If the tool returns an error, explain politely. On success, summarize key points: today's range, "
        "notable conditions (rain periods), and overall trend. If user asks for specific hours, extract them from forecast_hours."
    ),
    tools=[get_weather],
)

# Alias to align with tutorial snippet referencing `weather_agent`
weather_agent = root_agent
