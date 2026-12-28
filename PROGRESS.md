# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M10 — Historical test resurrection (complete, opening PR)
- **Current Branch:** `feat/m10-resurrection-engine`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `eedaaa0` (`origin/main`, M09 squash merge #10)
- **Open Pull Requests:** None
- **CI Status:** Green on M09

## Completed Work
- M00 (`#1`): Prior-art research, architecture, ADRs, threat model, execution isolation, contracts, algorithms, experiment protocol, release checklist.
- M01 (`#2`): Monorepo foundation (`engine/`, `packages/contracts/`, `apps/web/`), CLI, CI.
- M02 (`#3`): Hardened Git runner and bounded merge-aware history engine.
- M03 (`#4`): Python (`pytest`/`unittest`) and JS/TS (`jest`/`vitest`/`node:test`) discovery adapters + digest cache.
- M04 (`#5`): Deterministic multi-signal historical test genealogy engine.
- M05 (`#6`): Conservative assertion archaeology and strength classification.
- M06 (`#7`): Test graveyard, documentary deletion context, disablement observatory, snapshot history.
- M07 (`#8`): Multi-signal replacement candidate detection.
- M08 (`#9`): Immutable historical test reconstruction and static compatibility analyzer.
- M09 (`#10`): Fail-closed Docker/Podman isolated execution engine and approval enforcement.
- M10: Transplantation modes (`EXACT`, `MECHANICAL`, approval-gated `ASSISTED`), sealed `ExperimentPlan` builder, and baseline outcome classifier.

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
