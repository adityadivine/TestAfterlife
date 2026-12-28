# Architecture Decision Records (ADRs)

## ADR-001: Local-First Monorepo with Deterministic Core
- **Decision:** Build a Python 3.12+ deterministic engine (`uv` managed) and React/TypeScript/Vite frontend (`apps/web/`) sharing JSON Schema contracts (`packages/contracts/`).
- **Rationale:** Zero mandatory recurring paid infrastructure; local engine operates independently via CLI; static frontend deploys cleanly to GitHub Pages.

## ADR-002: Package Manager Compatibility (`npm` workspaces)
- **Decision:** Use `npm` workspaces for JS/TS monorepo management because `node` v22.15 and `npm` are preinstalled locally and in GitHub Actions without requiring global `pnpm` installation.
- **Rationale:** Reproducible installation across local Windows host and Linux CI runners.

## ADR-003: Hardened Git CLI Over Direct Repository Mutation
- **Decision:** Read historical objects via hardened `git` subprocesses using argument arrays, disabled hooks/filters/external diffs, explicit timeouts, and zero working-tree mutation.
- **Rationale:** Preserves original repositories untouched and prevents repository-controlled code execution during static mining.

## ADR-004: Conservative Deterministic Semantics First
- **Decision:** Use exact/structural fingerprinting and conservative predicate-domain reasoning for genealogy and assertion analysis. Never present heuristic scores as probabilities.
- **Rationale:** Reduces false deletion alerts and unsupported claims about test quality or regressions.

## ADR-005: Fail-Closed Containerized Resurrection
- **Decision:** Require Docker (or verified Podman) with non-root user, dropped capabilities, read-only rootfs where feasible, disabled networking, CPU/memory/PID/time limits, and immutable human-approved plan digests. Never fall back to host execution.
- **Rationale:** Historical tests and production code are untrusted inputs.

## ADR-006: Optional Local AI Decoupled From Core
- **Decision:** Isolate Ollama, LangChain, LangGraph, Sentence Transformers, and FAISS in an optional extra after the deterministic platform is complete.
- **Rationale:** Keeps core installation lightweight, CI independent of large model downloads, and guarantees deterministic findings remain authoritative.

## ADR-007: Licensing Separation
- **Decision:** Original TestAfterlife code is MIT-licensed. Recovered external historical tests retain their original licenses and are never auto-redistributed under MIT.
