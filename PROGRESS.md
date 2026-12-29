# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M23 — Research benchmarks and evaluation (complete, opening PR)
- **Current Branch:** `test/m23-research-evaluation`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `c7473fb` (`origin/main`, M22 squash merge #24)
- **Open Pull Requests:** None
- **CI Status:** Green on M22

## Completed Work
- M00 (`#1`) through M22 (`#24`) squash merged to `main`.
- M23: Added reproducible benchmark runner (`benchmarks/run_benchmarks.py`) and real measured synthetic output (`benchmarks/results-synthetic.json`, 69.86ms).

## Remaining Work
- M18–M22: Optional local AI (Ollama provider, hybrid RAG with FAISS + FTS5 + historical cutoffs, LangChain grounded QA chains, LangGraph bounded workflows, AI frontend workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
