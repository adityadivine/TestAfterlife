# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M11 — Behavioural survival matrix (complete, opening PR)
- **Current Branch:** `feat/m11-survival-matrix`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `82ea7c7` (`origin/main`, M10 squash merge #11)
- **Open Pull Requests:** None
- **CI Status:** Green on M10

## Completed Work
- M00 (`#1`) through M10 (`#11`) squash merged to `main`.
- M11: Behavioural survival matrix (`survival/matrix.py`) with non-interpolated untested cells and non-monotonic transition localization.
- M11: Unit tests (`tests/unit/test_survival.py`).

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
