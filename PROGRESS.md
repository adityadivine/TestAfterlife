# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M19 — Hybrid RAG and historical cutoffs (complete, opening PR)
- **Current Branch:** `feat/m19-hybrid-rag`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `63d847e` (`origin/main`, M18 squash merge #20)
- **Open Pull Requests:** None
- **CI Status:** Green on M18

## Completed Work
- M00 (`#1`) through M18 (`#20`) squash merged to `main`.
- M19: Hybrid evidence index (`ai/retrieval/hybrid_index.py`) combining SQLite FTS5 keyword search + vector cosine similarity via Reciprocal Rank Fusion (RRF), sensitive file exclusion, secret redaction, persistence/reopen, and strict historical cutoff filtering.
- M19: Unit tests (`tests/unit/test_hybrid_rag.py`).

## Remaining Work
- M18–M22: Optional local AI (Ollama provider, hybrid RAG with FAISS + FTS5 + historical cutoffs, LangChain grounded QA chains, LangGraph bounded workflows, AI frontend workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
