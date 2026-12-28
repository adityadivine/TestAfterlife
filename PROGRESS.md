# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M15 — Local API and job management (complete, opening PR)
- **Current Branch:** `feat/m15-local-api`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `642d040` (`origin/main`, M14 squash merge #16)
- **Open Pull Requests:** None
- **CI Status:** Green on M14

## Completed Work
- M00 (`#1`) through M14 (`#16`) squash merged to `main` (including GitHub Pages `#13`).
- M15: Loopback-only FastAPI server (`api/app.py`) with ephemeral Bearer token auth, `Host` header DNS rebinding guard, strict CORS, CRUD for repositories/investigations/evidence, job cancel, and SSE stream with sequence IDs.
- M15: Integration & security tests (`tests/integration/test_api.py`).

## Remaining Work
- M11–M15: Survival matrix, lost protection analysis, restoration recommendations, SQLite/CAS storage & contract parity, loopback FastAPI + SSE.
- M16–M17: Full React workbench (Static + Connected modes).
- M18–M22: Optional local AI (Ollama, hybrid RAG, LangChain, LangGraph, AI workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
