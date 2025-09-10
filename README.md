# ADK Tutorial Agent

Scaffold for building an AI Agent using an (assumed) Agent Development Kit (ADK) in Python.

## Features

- Structured Python package inside `src/`
- CLI entrypoint using Typer (`adk-agent`)
- Environment-based configuration via `.env`
- Sample tool + agent loop placeholder
- Testing setup (pytest + pytest-asyncio)
- Ruff + mypy configuration

## Project Layout

```text
pyproject.toml
README.md
src/
  adk_tut/
    __init__.py
    config.py
    tools.py
    agent.py
    main.py
tests/
  test_smoke.py
.env.example
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install --upgrade pip
pip install -e .[dev]
cp .env.example .env
```

## Running the Agent CLI

```bash
adk-agent run "Hello agent"
```

## Development Tasks

```bash
pytest -q
ruff check .
mypy .
pytest -q tests/test_gemini_live.py  # optional live Gemini test (requires key)
```

## Configuration

Use `.env` to supply secrets / API keys for Google AI Studio (Gemini):

```env
GOOGLE_API_KEY=your_google_ai_studio_key
MODEL_NAME=gemini-1.5-flash
```

See `config.py` for loading logic.

The test suite will automatically load `.env` (see `tests/conftest.py`). The live Gemini test is skipped if no `GOOGLE_API_KEY` is present.

## Extending

1. Add new tool functions in `tools.py` and export them.
2. Register tools in `agent.py`.
3. Implement actual ADK agent loop (placeholder provided).
4. Add tests in `tests/`.

## License

MIT
