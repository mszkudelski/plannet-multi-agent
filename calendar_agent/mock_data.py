"""Mock calendar data separated from agent logic.

Provides deterministic in-memory events for today and surrounding days.
Splitting this out keeps `agent.py` focused on tool/interface logic.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import List, Dict

def _dt(base: date, day_offset: int, hour: int, minute: int) -> datetime:
    d = base + timedelta(days=day_offset)
    return datetime(d.year, d.month, d.day, hour, minute)

def build_mock_events(base: date) -> List[Dict]:
    """Generate deterministic mock events for today and next 3 days (plus one past)."""
    return [
        # Yesterday (context)
        {
            "id": f"evt-{(base - timedelta(days=1)).isoformat()}-retro",
            "name": "Sprint Retro",
            "start_time": _dt(base, -1, 15, 0),
            "end_time": _dt(base, -1, 16, 0),
            "city": "Poznań",
            "environment": "indoor",
        },
        # Today (day 0)
        {
            "id": f"evt-{base.isoformat()}-daily-standup",
            "name": "Daily Standup",
            "start_time": _dt(base, 0, 9, 0),
            "end_time": _dt(base, 0, 9, 15),
            "city": "Poznań",
            "environment": "indoor",
        },
        {
            "id": f"evt-{base.isoformat()}-lunch-mentor",
            "name": "Mentorship Lunch",
            "start_time": _dt(base, 0, 12, 30),
            "end_time": _dt(base, 0, 13, 30),
            "city": "Warszawa",
            "environment": "indoor",
        },
        {
            "id": f"evt-{base.isoformat()}-evening-run",
            "name": "Evening Park Run",
            "start_time": _dt(base, 0, 18, 0),
            "end_time": _dt(base, 0, 18, 45),
            "city": "Poznań",
            "environment": "outdoor",
        },
        # Day +1
        {
            "id": f"evt-{(base + timedelta(days=1)).isoformat()}-product-sync",
            "name": "Product Sync",
            "start_time": _dt(base, 1, 10, 0),
            "end_time": _dt(base, 1, 11, 0),
            "city": "Kraków",
            "environment": "indoor",
        },
        {
            "id": f"evt-{(base + timedelta(days=1)).isoformat()}-ai-webinar",
            "name": "AI Webinar: Agents 101",
            "start_time": _dt(base, 1, 17, 30),
            "end_time": _dt(base, 1, 19, 0),
            "city": "Online",
            "environment": "online",
        },
        {
            "id": f"evt-{(base + timedelta(days=1)).isoformat()}-team-picnic",
            "name": "Team Picnic",
            "start_time": _dt(base, 1, 12, 0),
            "end_time": _dt(base, 1, 14, 0),
            "city": "Kraków",
            "environment": "outdoor",
        },
        # Day +2
        {
            "id": f"evt-{(base + timedelta(days=2)).isoformat()}-client-workshop",
            "name": "Client Workshop",
            "start_time": _dt(base, 2, 9, 30),
            "end_time": _dt(base, 2, 12, 0),
            "city": "Warszawa",
            "environment": "indoor",
        },
        {
            "id": f"evt-{(base + timedelta(days=2)).isoformat()}-evening-jog",
            "name": "Evening Jog",
            "start_time": _dt(base, 2, 19, 0),
            "end_time": _dt(base, 2, 19, 40),
            "city": "Warszawa",
            "environment": "outdoor",
        },
        # Day +3
        {
            "id": f"evt-{(base + timedelta(days=3)).isoformat()}-hackathon-kickoff",
            "name": "Hackathon Kickoff",
            "start_time": _dt(base, 3, 11, 0),
            "end_time": _dt(base, 3, 12, 30),
            "city": "Poznań",
            "environment": "indoor",
        },
        {
            "id": f"evt-{(base + timedelta(days=3)).isoformat()}-rooftop-networking",
            "name": "Rooftop Networking",
            "start_time": _dt(base, 3, 17, 0),
            "end_time": _dt(base, 3, 19, 0),
            "city": "Poznań",
            "environment": "outdoor",
        },
    ]


TODAY = date.today()
EVENTS = build_mock_events(TODAY)

__all__ = ["EVENTS", "TODAY", "build_mock_events"]
