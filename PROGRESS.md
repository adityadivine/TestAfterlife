# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M14 — Storage and reproducibility (complete, opening PR)
- **Current Branch:** `feat/m14-storage-and-contracts`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `8796ecd` (`origin/main`, M13 squash merge #15)
- **Open Pull Requests:** None
- **CI Status:** Green on M13

## Completed Work
- M00 (`#1`) through M13 (`#15`) squash merged to `main` (including GitHub Pages `#13`).
- M14: Content-addressed store (`storage/cas.py`) with SHA-256 deduplication, byte quota, and read-time integrity verification.
- M14: SQLite persistence (`storage/sqlite_store.py`) with schema migrations, foreign keys, WAL mode, transactional writes, and strict `InvestigationBundle` JSON import validation.
- M14: Unit tests (`tests/unit/test_storage.py`).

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
