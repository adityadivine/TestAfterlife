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


@app.command()
def scan(
    repo_path: str = typer.Argument(..., help="Path to a local Git repository."),
    max_commits: int = typer.Option(25, "--max-commits", min=1, max=500),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON output."),
) -> None:
    """Scan a local Git repository's history safely without modifying it."""
    from testafterlife.history.service import traverse_history

    result = traverse_history(repo_path, max_commits=max_commits)
    summary = {
        "repo_path": result.repo_path,
        "scope": result.scope.value,
        "is_shallow": result.is_shallow,
        "truncated": result.truncated,
        "commits_scanned": len(result.commits),
        "limitations": result.limitations,
    }
    if json_output:
        typer.echo(json.dumps(summary, indent=2))
        return
    typer.echo(
        f"Scanned {summary['commits_scanned']} commits in {summary['repo_path']} "
        f"(scope={summary['scope']}, truncated={summary['truncated']})"
    )


@app.command()
def serve(
    db_path: str = typer.Option(".testafterlife/state.sqlite", "--db", help="SQLite DB path."),
    port: int = typer.Option(8000, "--port", min=1024, max=65535),
) -> None:
    """Start the authenticated loopback-only FastAPI server (127.0.0.1 only)."""
    import secrets

    import uvicorn

    from testafterlife.api.app import create_app
    from testafterlife.storage.sqlite_store import SQLiteStore

    token = secrets.token_urlsafe(32)
    store = SQLiteStore(db_path)
    api = create_app(store, session_token=token)
    typer.echo(f"TestAfterlife API listening on http://127.0.0.1:{port}")
    typer.echo(f"Ephemeral session token (keep secret): {token}")
    uvicorn.run(api, host="127.0.0.1", port=port)


if __name__ == "__main__":
    app()
