"""Mock weather configuration separated from agent logic.

Contains supported cities metadata used by `agent.py` to synthesize forecasts.
Splitting this data out allows future replacement with real API adapters
without touching tool wiring.
"""
from __future__ import annotations

CITY_META = {
    "poznan": {"name": "Poznań", "base_temp": 20},
    "warsaw": {"name": "Warszawa", "base_temp": 21.5},
    "krakow": {"name": "Kraków", "base_temp": 22.5},
}

__all__ = ["CITY_META"]
