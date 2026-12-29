"""Local Ollama HTTP provider (loopback-only default, no cloud fallback, no auto-download)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from urllib.parse import urlparse

from pydantic import BaseModel, Field


class OllamaStatus(BaseModel):
    available: bool
    base_url: str
    models: list[str] = Field(default_factory=list)
    error: str | None = None


class GenerationResult(BaseModel):
    model: str
    content: str
    done: bool = True
    is_mock: bool = False


class OllamaProvider:
    """Minimal dependency-free Ollama HTTP client restricted to loopback or explicit URL."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        *,
        timeout_seconds: int = 30,
        allow_non_loopback: bool = False,
    ) -> None:
        parsed = urlparse(base_url)
        if parsed.scheme not in {"http", "https"}:
            raise ValueError(f"Unsupported Ollama URL scheme: {parsed.scheme!r}")
        host = (parsed.hostname or "").lower()
        if not allow_non_loopback and host not in {"127.0.0.1", "localhost", "::1"}:
            raise ValueError(
                f"Non-loopback Ollama host rejected ({host!r}); refusing silent external egress."
            )
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def check_availability(self) -> OllamaStatus:
        url = f"{self.base_url}/api/tags"
        req = urllib.request.Request(url, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=min(self.timeout_seconds, 5)) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                models = [str(m["name"]) for m in data.get("models", []) if "name" in m]
                return OllamaStatus(available=True, base_url=self.base_url, models=models)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            return OllamaStatus(available=False, base_url=self.base_url, error=str(exc))

    def generate(self, model: str, prompt: str, *, system: str = "") -> GenerationResult:
        if not model.strip():
            raise ValueError("Model name must not be empty.")
        payload = json.dumps(
            {
                "model": model,
                "prompt": prompt,
                "system": system,
                "stream": False,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return GenerationResult(
            model=model,
            content=str(data.get("response", "")),
            done=bool(data.get("done", True)),
        )
