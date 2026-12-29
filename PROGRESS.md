# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M20 — Grounded QA & citation validation (complete, opening PR)
- **Current Branch:** `feat/m20-langchain-intelligence`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `83681e4` (`origin/main`, M19 squash merge #21)
- **Open Pull Requests:** None
- **CI Status:** Green on M19

## Completed Work
- M00 (`#1`) through M19 (`#21`) squash merged to `main`.
- M20: Grounded QA prompt framing (untrusted `<evidence>` delimiters), Pydantic claim/response models, and deterministic citation validator rejecting fabricated and post-cutoff citations (`ai/chains/grounded_qa.py`).
- M20: Unit tests (`tests/unit/test_grounded_qa.py`).

## Remaining Work
- M18–M22: Optional local AI (Ollama provider, hybrid RAG with FAISS + FTS5 + historical cutoffs, LangChain grounded QA chains, LangGraph bounded workflows, AI frontend workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
