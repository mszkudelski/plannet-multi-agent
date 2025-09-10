# Step 1 Weather & Calendar Agents (Google ADK)

Minimal implementation of the tutorial "Step 1: Your First Agent - Basic Weather Lookup" using the Google Agent Development Kit (ADK). Extended with a mock calendar agent.

## What This Contains

* Weather agent `weather_agent_v1` with tool `get_weather` (mock forecast for selected Polish cities)
* Calendar agent `calendar_agent_v1` with tools:
	* `get_today_events()` – list events for today
	* `get_events_for_day(date)` – list events for a specific date (YYYY-MM-DD)
	* `get_event_details(event_id)` – fetch a single event's details
* Session + Runner wiring and an async helper (`call_agent_async`)
* Demo conversation (`run_demo`) and CLI entry point `adk-step1-demo`

## Install

```bash
python3 -m venv .venv  # Use python3 explicitly; 'python' may point to Python 2.7 on macOS
source .venv/bin/activate
pip install --upgrade pip
pip install -e .[dev]
```

## Configure API Key

Set your Gemini API key (required for real model responses). You can export it or place it in a `.env` file.

```bash
export GOOGLE_API_KEY=your_key_here  # shell export
# or create a .env file in the project root containing:
# GOOGLE_API_KEY=your_key_here
```

## Run Weather Demo

```bash
adk-step1-demo  # Ensure your virtualenv (Python 3) is active
```

You should see forecast queries for supported cities (e.g. Poznań, Warszawa, Kraków) and an error for unsupported.

## Run Calendar Agent

You can start an interactive calendar agent session:

```bash
adk run calendar_agent
```

Example prompts you can try:

* "What meetings do I have today?"
* "List events for tomorrow"
* "Show events on 2025-09-15"
* After listing, copy an event id and ask: "Details for evt-2025-09-15-daily-standup"

## Run Tests

```bash
pytest -q
```

Tests cover:
 
* Tool success / error output structure
* Basic agent round‑trip (async)

## Next Steps

To continue the tutorial, you could:

* Add persistence or real calendar API integration (e.g. Google Calendar) behind feature flags.
* Implement event creation / update tools with validation.
* Add multi‑model support (Step 2) or delegation agents (Step 3) in new modules (`step2.py`).

## License

MIT
