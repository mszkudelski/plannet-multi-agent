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
```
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
```

## Configuration
Use `.env` to supply secrets / API keys:
```
OPENAI_API_KEY=sk-...
MODEL_NAME=gpt-4o
```
See `config.py` for read logic.

## Extending
1. Add new tool functions in `tools.py` and export them.
2. Register tools in `agent.py`.
3. Implement actual ADK agent loop (placeholder provided).
4. Add tests in `tests/`.

## License
MIT
