# Step 1 Weather Agent (Google ADK)

Minimal implementation of the tutorial "Step 1: Your First Agent - Basic Weather Lookup" using the Google Agent Development Kit (ADK).

## What This Contains

* A single tool `get_weather` (mock / in‑memory data for New York, London, Tokyo)
* A single agent `weather_agent_v1` configured with that tool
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

## Run Demo

```bash
adk-step1-demo  # Ensure your virtualenv (Python 3) is active
```

You should see three queries: London (success), Paris (error message), New York (success).

## Run Tests

```bash
pytest -q
```

Tests cover:
 
* Tool success / error output structure
* Basic agent round‑trip (async)

## Next Steps

To continue the tutorial, add multi‑model support (Step 2) or delegation agents (Step 3) in new modules (e.g. `step2.py`).

## License

MIT
