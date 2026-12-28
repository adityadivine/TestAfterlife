# PLAN.md — TestAfterlife Engineering Plan

## 1. Product Vision
TestAfterlife is an open-source software archaeology and historical test resurrection laboratory centered on the **historical test lineage** abstraction. It recovers deleted and modified tests from Git history, traces how behavioural expectations evolved, evaluates replacement candidates, executes historical tests against selected revisions inside isolated containers, and generates evidence-backed restoration recommendations.

## 2. Research Conclusions
From `RESEARCH.md`:
- Individual techniques exist (DELTEST deletion mining, Goalline/TestDelta base-to-head replay, GRAFTER transplantation, PyDriller mining, PIT/Stryker/mutmut mutation testing, Daikon invariants).
- TestAfterlife differentiates by unifying these into a deterministic, local-first, reproducible lineage-centric laboratory with conservative assertion-implication reasoning, approval-gated isolated resurrection, behavioural survival matrices, and optional evidence-grounded local AI.
- We do not claim absolute originality or zero total operating cost; the product requires zero **mandatory recurring paid infrastructure**.

## 3. Scope & Non-Goals
### In Scope (Deterministic Core)
- Public/local Git repository acquisition, bounded merge-aware history traversal, rename detection.
- Syntax-aware discovery for Python (`pytest`, `unittest`) and JS/TS (`Jest`, `Vitest`, Node `node:test`).
- Historical test identity, event detection, multi-signal lineage reconstruction with ambiguity preserved.
- Assertion extraction and conservative predicate strength classification.
- Test graveyard, deletion context (documented vs inferred), disablement observatory, snapshot archaeology.
- Replacement candidate detection without unsupported equivalence claims.
- Historical test reconstruction, compatibility analysis, transplantation (exact, mechanical, approved assisted).
- Fail-closed Docker/Podman isolated execution with immutable approval-gated experiment plans.
- Behavioural survival matrix and non-monotonic transition localization.
- Lost regression protection (coverage differential + optional bounded mutation analysis).
- Restoration recommendations, patch export, reproducible reports (JSON, CSV, Markdown, safe HTML).
- SQLite + content-addressed storage, versioned JSON contracts, CLI, loopback FastAPI API with SSE.
- React/TypeScript/Vite workbench (Static mode for GitHub Pages + Connected mode).

### In Scope (Optional Local AI, after deterministic core)
- Ollama provider, Sentence Transformers + FAISS + SQLite FTS5 hybrid RAG with historical cutoffs.
- Production LangChain grounded QA and explanation chains.
- Genuine LangGraph bounded investigation workflows with SQLite checkpoints and approval pauses.
- Complete AI frontend workspace.

### Non-Goals
- Hosted SaaS, paid LLM/embedding APIs, or cloud vector databases.
- Automatic modification of external repositories or automatic PR creation against them.
- Unrestricted AI terminal/filesystem/network access.
- Executing untrusted repository code directly on the host.
- Treating heuristic scores as calibrated probabilities or assertion failures as automatic regressions.

## 4. Architecture
See `docs/architecture/ARCHITECTURE.md`, `docs/architecture/DATA_FLOW.md`, and `docs/architecture/DECISIONS.md`.

## 5. Milestones & Dependencies

| Milestone | Branch | Summary | Key Dependencies |
|---|---|---|---|
| M00 | `docs/m00-research-and-architecture` | Research, architecture, threat model, contracts, planning | None |
| M01 | `feat/m01-monorepo-foundation` | Monorepo, `engine/`, `apps/web/`, `packages/contracts/`, CLI, CI | M00 |
| M02 | `feat/m02-repository-history` | Git acquisition, bounded traversal, commit graph, renames, source retrieval | M01 |
| M03 | `feat/m03-framework-discovery` | Python & JS/TS adapters, syntax-aware parsing, identities, fingerprints | M02 |
| M04 | `feat/m04-test-genealogy` | Event detection, lineage graph, splits/merges, ambiguity | M03 |
| M05 | `feat/m05-assertion-archaeology` | Assertion extraction, diffs, conservative strength classification | M03 |
| M06 | `feat/m06-test-graveyard` | Deleted test inventory, deletion context, disablement, snapshots | M04, M05 |
| M07 | `feat/m07-replacement-detection` | Multi-signal replacement candidates and evidence-backed ranking | M04, M05 |
| M08 | `feat/m08-test-reconstruction` | Exact source recovery, fixtures, helpers, snapshots, compatibility | M03, M06 |
| M09 | `feat/m09-isolated-execution` | Docker/Podman preflight, plan approval, limits, network off, cleanup | M01 |
| M10 | `feat/m10-resurrection-engine` | Transplantation modes, baseline verification, outcome classification | M08, M09 |
| M11 | `feat/m11-survival-matrix` | Revision sampling, survival matrix, transition localization, caching | M10 |
| M12 | `feat/m12-lost-protection-analysis` | Coverage diff, bounded mutation analysis, lost protection findings | M10 |
| M13 | `feat/m13-restoration-recommendations` | Transparent recommendations, unified diff patch export, reports | M06, M07, M11, M12 |
| M14 | `feat/m14-storage-and-contracts` | SQLite migrations, CAS, import/export, cross-runtime contract parity | M01–M13 |
| M15 | `feat/m15-local-api` | Loopback FastAPI, auth, jobs, SSE, cancellation, security | M14 |
| M16 | `feat/m16-core-workbench` | Static/connected modes, landing, observatory, graveyard, genealogy, library | M14, M15 |
| M17 | `feat/m17-advanced-workspaces` | Assertions, survival matrix, resurrection lab, replacements, protection, reports | M16 |
| M18 | `feat/m18-local-ai-foundation` | Optional AI deps, Ollama, embeddings, FAISS, diagnostics | M15 |
| M19 | `feat/m19-hybrid-rag` | Evidence ingestion, chunking, FAISS + FTS5 + RRF, historical cutoffs | M18 |
| M20 | `feat/m20-langchain-intelligence` | Real LangChain chains, structured outputs, citation validator | M19 |
| M21 | `feat/m21-langgraph-investigations` | Real LangGraph workflows, checkpoints, approval pauses | M20 |
| M22 | `feat/m22-ai-workspace` | Full React AI workspace, streaming, citations, proposals | M17, M21 |
| M23 | `test/m23-research-evaluation` | Labeled benchmarks, discovery/genealogy/assertion/AI eval | M17, M22 |
| M24 | `chore/m24-production-hardening` | Security/perf/a11y/browser/license/Pages/README hardening | M23 |
| M25 | `audit/m25-comprehensive-review` | Independent full audit & remediation plan | M24 |
| M26 | `fix/m26-audit-remediation` | Audit remediation, regression tests, final release readiness | M25 |

## 6. Security Boundaries
- Untrusted Git repos and historical tests are parsed statically without execution.
- Git subprocesses run with disabled hooks, filters, credential helpers, and external diffs.
- Dynamic execution occurs only in approved, non-root, network-disabled, capability-dropped, resource-limited containers.
- Local API binds to `127.0.0.1` only with ephemeral bearer/session token auth.
- Exported HTML/CSV/JSON artifacts neutralize XSS, CSV formula injection, and path leaks.

## 7. Testing Strategy
Unit, property-based, Git integration, framework adapter, parser, genealogy accuracy, assertion soundness, contract parity (Python & TypeScript), SQLite migration, security regression, container isolation (with real Docker), API/SSE integration, Vitest/RTL, Playwright browser tests, and optional AI smoke tests.

## 8. Deployment Strategy
- Static frontend deployed to GitHub Pages via GitHub Actions on `main` (configured base path, hash/SPA fallback).
- Local engine distributed as a Python package (`uv` / `pip`) with optional `[ai]` extra.

## 9. Definition of Done
See `AGENTS.md`. Every milestone requires verified implementation, tests, documentation, `PROGRESS.md` update, green required CI on exact PR head, and squash merge to `main`.
