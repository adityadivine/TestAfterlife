# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M22 — AI frontend workspace (complete, opening PR)
- **Current Branch:** `feat/m22-ai-workspace`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `73123b6` (`origin/main`, M21 squash merge #23)
- **Open Pull Requests:** None
- **CI Status:** Green on M21

## Completed Work
- M00 (`#1`) through M21 (`#23`) squash merged to `main`.
- M22: Optional AI Assistant workspace (`/ai`) in `apps/web/` with honest Static Mode offline disclosure, historical cutoff picker, contextual quick actions, workflow preview, and Ollama setup instructions + Vitest coverage.

## Remaining Work
- M18–M22: Optional local AI (Ollama provider, hybrid RAG with FAISS + FTS5 + historical cutoffs, LangChain grounded QA chains, LangGraph bounded workflows, AI frontend workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
