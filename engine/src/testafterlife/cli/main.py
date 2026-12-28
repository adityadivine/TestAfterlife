"""Command-line interface for TestAfterlife."""

from __future__ import annotations

import json
import shutil
import sys
from typing import Any

import typer

from testafterlife import __version__

app = typer.Typer(
    name="testafterlife",
    help="Software archaeology and historical test resurrection laboratory.",
    no_args_is_help=True,
)


def _check_binary(name: str) -> dict[str, Any]:
    path = shutil.which(name)
    return {"available": path is not None, "path": path}


@app.command()
def version() -> None:
    """Print the TestAfterlife engine version."""
    typer.echo(f"testafterlife {__version__}")


@app.command()
def doctor(
    json_output: bool = typer.Option(False, "--json", help="Emit JSON diagnostics."),
) -> None:
    """Inspect local runtime capabilities (git, python, container runtimes, optional AI)."""
    tools: dict[str, dict[str, Any]] = {
        "git": _check_binary("git"),
        "docker": _check_binary("docker"),
        "podman": _check_binary("podman"),
        "node": _check_binary("node"),
        "ollama": _check_binary("ollama"),
    }
    report: dict[str, Any] = {
        "version": __version__,
        "python": sys.version.split()[0],
        "tools": tools,
        "deterministic_ready": shutil.which("git") is not None,
    }
    if json_output:
        typer.echo(json.dumps(report, indent=2))
        return
    typer.echo(f"TestAfterlife v{__version__} (Python {report['python']})")
    for tool, info in tools.items():
        status = f"OK ({info['path']})" if info["available"] else "missing"
        typer.echo(f"  {tool:8s}: {status}")
    typer.echo(f"Deterministic core ready: {report['deterministic_ready']}")


if __name__ == "__main__":
    app()
