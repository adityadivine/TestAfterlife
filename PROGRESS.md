# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M16 — Core frontend workbench (complete, opening PR)
- **Current Branch:** `feat/m16-core-workbench`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `543ba40` (`origin/main`, M15 squash merge #17)
- **Open Pull Requests:** None
- **CI Status:** Green on M15

## Completed Work
- M00 (`#1`) through M15 (`#17`) squash merged to `main` (including GitHub Pages `#13`).
- M16: Interactive React/TypeScript/HashRouter workbench (`apps/web/`) with Overview, Observatory, Test Graveyard (search/filter), Genealogy Explorer, Assertion Archaeology, **Behavioural Survival Matrix** (clickable cell evidence, untested never interpolated), and Investigation Library (v1 JSON export + validation).
- Clearly labeled Static Mode banner and Synthetic Demo Data badge.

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
