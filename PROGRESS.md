# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M21 — Bounded investigation workflows (complete, opening PR)
- **Current Branch:** `feat/m21-langgraph-investigations`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `7506cd3` (`origin/main`, M20 squash merge #22)
- **Open Pull Requests:** None
- **CI Status:** Green on M20

## Completed Work
- M00 (`#1`) through M20 (`#22`) squash merged to `main`.
- M21: Bounded typed-state investigation workflow (`ai/agents/workflow.py`) with step budgets, SQLite checkpoint persistence/reload, and mandatory `PAUSED_FOR_APPROVAL` gate before experiment execution.
- M21: Unit tests (`tests/unit/test_workflow.py`).

## Remaining Work
- M18–M22: Optional local AI (Ollama provider, hybrid RAG with FAISS + FTS5 + historical cutoffs, LangChain grounded QA chains, LangGraph bounded workflows, AI frontend workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
