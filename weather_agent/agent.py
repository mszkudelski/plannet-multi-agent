"""ADK CLI compatible agent module for Step 1 weather lookup.

Defines:
  root_agent: the Agent instance discovered by `adk run weather_agent`.
"""
from __future__ import annotations

from google.adk.agents import Agent


def get_weather(city: str) -> dict:
    """Mock weather tool for a few known cities.

    Returns a dict with keys: status, report | error_message.
    """
    city_key = city.lower().replace(" ", "")
    data = {
        "newyork": "The weather in New York is sunny with a temperature of 25°C.",
        "london": "It's cloudy in London with a temperature of 15°C.",
        "tokyo": "Tokyo is experiencing light rain and a temperature of 18°C.",
    }
    if city_key in data:
        return {"status": "success", "report": data[city_key]}
    return {
        "status": "error",
        "error_message": f"Sorry, I don't have weather information for '{city}'.",
    }


root_agent = Agent(
    name="weather_agent_v1",
    model="gemini-2.5-flash",
    description="Provides weather information for specific cities.",
    instruction=(
        "You are a helpful weather assistant. "
        "When the user asks for the weather in a specific city, use the 'get_weather' tool. "
        "If the tool returns an error, inform the user politely; otherwise present the report clearly."
    ),
    tools=[get_weather],
)

# Alias to align with tutorial snippet referencing `weather_agent`
weather_agent = root_agent
