"""Authenticated loopback-only FastAPI server with SSE job event streaming."""

from __future__ import annotations

import asyncio
import json
import secrets
from collections.abc import AsyncGenerator
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from testafterlife import __version__
from testafterlife.contracts.models import InvestigationBundle, RepositoryRecord
from testafterlife.isolation.preflight import detect_container_runtime
from testafterlife.storage.sqlite_store import SQLiteStore

_ALLOWED_HOSTS = {"127.0.0.1", "localhost", "testserver"}


def create_app(
    store: SQLiteStore,
    *,
    session_token: str | None = None,
    allowed_origins: list[str] | None = None,
) -> FastAPI:
    """Create a loopback-hardened FastAPI application."""
    token = session_token or secrets.token_urlsafe(32)
    origins = allowed_origins or ["http://127.0.0.1:5173", "http://localhost:5173"]
    cancelled_jobs: set[str] = set()

    app = FastAPI(
        title="TestAfterlife Local Engine API",
        version=__version__,
        docs_url=None,
        redoc_url=None,
    )
    app.state.session_token = token
    app.state.store = store

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.middleware("http")
    async def host_header_guard(request: Request, call_next: Any) -> Any:
        host_header = request.headers.get("host", "")
        host_only = host_header.split(":", 1)[0].strip().lower()
        if host_only not in _ALLOWED_HOSTS:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"detail": "Disallowed Host header (loopback only)."},
            )
        return await call_next(request)

    def require_auth(authorization: str | None = Header(default=None)) -> None:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing Bearer session token.",
            )
        provided = authorization.removeprefix("Bearer ").strip()
        if not secrets.compare_digest(provided, token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid session token.",
            )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__, "mode": "loopback"}

    @app.get("/capabilities", dependencies=[Depends(require_auth)])
    def capabilities() -> dict[str, Any]:
        rt = detect_container_runtime()
        return {
            "version": __version__,
            "container_runtime": rt.model_dump(),
            "deterministic_core": True,
            "ai_enabled": False,
        }

    @app.get("/repositories", dependencies=[Depends(require_auth)])
    def list_repositories() -> list[RepositoryRecord]:
        return store.list_repositories()

    @app.post("/repositories", dependencies=[Depends(require_auth)], status_code=201)
    def add_repository(repo: RepositoryRecord) -> RepositoryRecord:
        store.save_repository(repo)
        return repo

    @app.get("/investigations", dependencies=[Depends(require_auth)])
    def list_investigations() -> list[InvestigationBundle]:
        return store.list_investigations()

    @app.post("/investigations", dependencies=[Depends(require_auth)], status_code=201)
    def save_investigation(bundle: InvestigationBundle) -> InvestigationBundle:
        store.save_investigation(bundle)
        return bundle

    @app.get("/investigations/{inv_id}", dependencies=[Depends(require_auth)])
    def get_investigation(inv_id: str) -> InvestigationBundle:
        inv = store.get_investigation(inv_id)
        if inv is None:
            raise HTTPException(status_code=404, detail="Investigation not found.")
        return inv

    @app.get("/evidence/{evidence_id}", dependencies=[Depends(require_auth)])
    def get_evidence(evidence_id: str) -> Any:
        item = store.get_evidence(evidence_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Evidence item not found.")
        return item

    @app.post("/jobs/{job_id}/cancel", dependencies=[Depends(require_auth)])
    def cancel_job(job_id: str) -> dict[str, str]:
        cancelled_jobs.add(job_id)
        return {"job_id": job_id, "status": "cancelled"}

    @app.get("/jobs/{job_id}/events", dependencies=[Depends(require_auth)])
    async def stream_job_events(job_id: str) -> StreamingResponse:
        async def event_gen() -> AsyncGenerator[str, None]:
            seq = 1
            payload = {"job_id": job_id, "seq": seq, "status": "connected"}
            yield f"id: {seq}\nevent: status\ndata: {json.dumps(payload)}\n\n"
            await asyncio.sleep(0)
            seq += 1
            final_status = "cancelled" if job_id in cancelled_jobs else "idle"
            final_payload = {"job_id": job_id, "seq": seq, "status": final_status}
            yield f"id: {seq}\nevent: status\ndata: {json.dumps(final_payload)}\n\n"

        return StreamingResponse(event_gen(), media_type="text/event-stream")

    return app
