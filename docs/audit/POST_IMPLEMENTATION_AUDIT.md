# Post-Implementation Independent Audit Report (M27)

**Audit Date:** 2026-12-29  
**Baseline:** `main` at `0cb2a34` (M00–M26, PRs `#1`–`#28`)  
**CI Status:** `CI` (`52425887600`) and `Deploy GitHub Pages` (`52425887564`) both green on `main`.

## Executive Assessment
TestAfterlife has a clean, working deterministic foundation, strict security invariants, working SQLite/CAS persistence, authenticated loopback FastAPI, deployed static GitHub Pages workbench, and reproducible synthetic benchmarks.

However, independent inspection against the full specification identifies **high-value remediation items** that must be fixed in M28–M36 before claiming `BETA_WITH_LIMITATIONS` or `RESEARCH_PREVIEW_READY`:

| Severity | Count | Summary |
|---|---|---|
| Critical | 0 | No arbitrary host execution, credential exposure, or approval bypass in implemented paths. |
| High | 4 | (1) `genealogy/service.py` lacks many-to-one `TEST_MERGED` consolidation; (2) `assertions/analyzer.py` does not explicitly guard against `NaN` / floating-point tolerance / custom equality counterexamples; (3) `cli/main.py` only exposes `version` and `doctor` (missing `scan`, `graveyard`, `serve`); (4) `apps/web/` lacks Connected-mode API client integration to loopback FastAPI. |
| Medium | 4 | (1) `ai/retrieval/hybrid_index.py` uses `DeterministicHashEmbedder` only (needs FAISS/SentenceTransformers optional adapter & versioned index metadata); (2) `ai/agents/workflow.py` needs explicit `RETROSPECTIVE_INVESTIGATION` vs `HISTORICAL_KNOWLEDGE_RECONSTRUCTION` query modes; (3) `survival/matrix.py` needs explicit duplicate/conflicting observation detection; (4) `isolation/runner.py` needs live container verification when a pinned image is present. |
| Low | 2 | (1) `npm audit` transitive dev dependency advisory (`SEC-003`); (2) JS/TS discovery uses balanced-brace scanner instead of Tree-sitter bindings. |

## Remediation Sequence
- **M28** (`fix/m28-genealogy-assertion-correctness`): Add `TEST_MERGED` consolidation, strengthen assertion counterexamples (`NaN`, `float` tolerance, custom equality note).
- **M29** (`fix/m29-resurrection-experiment-security`): Add cross-investigation approval reuse test, TOCTOU digest re-verification, and live isolation smoke test harness (runs safely when image available, skips cleanly when absent).
- **M30** (`fix/m30-survival-regression-analysis`): Add duplicate/conflicting observation detection in `survival/matrix.py` and `HISTORICAL_KNOWLEDGE_RECONSTRUCTION` vs `RETROSPECTIVE_INVESTIGATION` query mode enum.
- **M31** (`feat/m31-semantic-retrieval`): Add index metadata versioning, stale-index detection, safe deletion, and optional FAISS/SentenceTransformers adapter boundary.
- **M32** (`fix/m32-ai-integration`): Integrate query modes into `grounded_qa.py` & `workflow.py` with explicit temporal abstention and optional LangChain/LangGraph documentation.
- **M33** (`fix/m33-frontend-completion`): Add Connected-mode loopback API client (`apps/web/src/lib/apiClient.ts`) with ephemeral Bearer token input (never persisted to storage) + UI status check.
- **M34** (`test/m34-real-world-evaluation`): Expand synthetic benchmark runner (`benchmarks/run_benchmarks.py`) with `TEST_MERGED`, `NaN` counterexample, and conflicting survival observations; re-execute and record real results.
- **M35** (`chore/m35-production-hardening`): Expand CLI (`testafterlife serve` and `testafterlife scan`), update `README.md` with actual CLI commands.
- **M36** (`audit/m36-final-release-verification`): Final verification, `FINAL_RELEASE_READINESS.md` with evidence-based classification (`BETA_WITH_LIMITATIONS`).
