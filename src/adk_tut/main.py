from __future__ import annotations

import typer
from rich import print
from .agent import Agent

app = typer.Typer(help="ADK Tutorial Agent CLI")


@app.command()
def run(prompt: str = typer.Argument(..., help="User input / instruction")):
    """Run the agent once with the provided prompt."""
    agent = Agent()
    result = agent.run(prompt)
    print(f"[bold green]Result:[/bold green] {result}")


@app.command()
def tools():  # noqa: D401
    """List available tools."""
    from .tools import TOOLS

    for name in TOOLS:
        print(f"- {name}")


if __name__ == "__main__":  # pragma: no cover
    app()
