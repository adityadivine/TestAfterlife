# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M18 — Local AI foundation (complete, opening PR)
- **Current Branch:** `feat/m18-local-ai-foundation`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `f9adfa1` (`origin/main`, M17 squash merge #19)
- **Open Pull Requests:** None
- **CI Status:** Green on M17

## Completed Work
- M00 (`#1`) through M17 (`#19`) squash merged to `main` (including GitHub Pages `#13`).
- M18: Optional local AI foundation (`ai/models/ollama.py` loopback-only Ollama HTTP client, `ai/models/embeddings.py` `EmbeddingProvider` protocol + non-semantic `DeterministicHashEmbedder`, cosine similarity) with unit tests.

## Remaining Work
- M18–M22: Optional local AI (Ollama provider, hybrid RAG with FAISS + FTS5 + historical cutoffs, LangChain grounded QA chains, LangGraph bounded workflows, AI frontend workspace).
- M23–M26: Evaluation benchmarks, hardening, independent audit, remediation & release readiness.

## Environment Limitations
- `pnpm` and `podman` are not installed globally; using `npm` workspaces and `docker` 29.10.2.
- Live container image pulls are never performed automatically without explicit approval.

## Exact Next Action
Commit, push, open PR #11 for M10, verify CI, squash merge, and start M11 (`feat/m11-survival-matrix`).
