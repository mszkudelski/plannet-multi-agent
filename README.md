# Step 1 Weather & Calendar Agents (Google ADK)

Minimal implementation of the tutorial "Step 1: Your First Agent - Basic Weather Lookup" using the Google Agent Development Kit (ADK). Extended with a mock calendar agent.

## What This Contains

* Weather agent `weather_agent_v1` with tool `get_weather` (mock forecast for selected Polish cities)
* Calendar agent `calendar_agent_v1` with tools:
	* `get_today_events()` – list events for today
	* `get_events_for_day(date)` – list events for a specific date (YYYY-MM-DD)
	* `get_event_details(event_id)` – fetch a single event's details
* Planner/orchestrator agent `planner_agent_v1` that combines calendar + weather (registered as subagents) to produce preparation plans:
	* `prepare_day_plan(day?)` – plan for today (default) or given date
	* `prepare_multi_day_plan(days=2)` – aggregated plan for today + next days (max 5)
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

## Run Planner (Calendar + Weather) Agent

Launch the orchestrator that reasons over both events and weather:

```bash
adk run planner_agent
```

Prompt ideas:

* "How should I prepare for today?"
* "Plan for the next 3 days"
* "Give me a preparation plan for 2025-09-12"
* "Any weather risks for outdoor events tomorrow?"
* After a plan: "Show details for <event_id>"

The planner will (via subagents):

* Fetch calendar events
* Identify outdoor events (environment == outdoor)
* Pull weather once per city and scan the event time window
* Flag rain (>0.5mm) and strong wind (>35 kph)
* Suggest shifting by 1h earlier/later if that reduces precipitation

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
