# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M17 — Advanced frontend workspaces (complete, opening PR)
- **Current Branch:** `feat/m17-advanced-workspaces`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `484aed1` (`origin/main`, M16 squash merge #18)
- **Open Pull Requests:** None
- **CI Status:** Green on M16 (GitHub Pages deploying workbench)

## Completed Work
- M00 (`#1`) through M16 (`#18`) squash merged to `main` (including GitHub Pages `#13`).
- M17: Added Resurrection Laboratory (`/resurrection`), Restoration Recommendations & Patch Export (`/recommendations`), and Settings & Capabilities (`/settings`) workspaces with Vitest coverage.

## Remaining Work
- M18–M22: Optional local AI (Ollama provider, hybrid RAG with FAISS + FTS5 + historical cutoffs, LangChain grounded QA chains, LangGraph bounded workflows, AI frontend workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
