# Implementation Gaps Backlog (M27)

| ID | Severity | Milestone | Files | Gap & Required Fix |
|---|---|---|---|---|
| GAP-001 | High | M28 | `engine/src/testafterlife/genealogy/service.py` | Missing many-to-one `TEST_MERGED` consolidation detection when multiple previous tests collapse into one. |
| GAP-002 | High | M28 | `engine/src/testafterlife/assertions/analyzer.py` | Needs explicit conservative handling for `NaN` / floating-point comparisons and changed-input disclaimer. |
| GAP-003 | High | M35 | `engine/src/testafterlife/cli/main.py` | Only `version` and `doctor` CLI commands exist; add `scan` (real local Git scan) and `serve` (loopback FastAPI launcher). |
| GAP-004 | High | M33 | `apps/web/src/lib/apiClient.ts`, `apps/web/src/app/App.tsx` | Frontend lacks Connected-mode API client talking to loopback FastAPI with ephemeral in-memory token. |
| GAP-005 | Medium | M29 | `engine/src/testafterlife/isolation/runner.py` | Add explicit cross-investigation `repository_id` approval binding check and approval replay regression tests. |
| GAP-006 | Medium | M30 | `engine/src/testafterlife/survival/matrix.py` | Detect and flag duplicate/conflicting observations for the same `(lineage_id, revision)` rather than silently overwriting. |
| GAP-007 | Medium | M31 | `engine/src/testafterlife/ai/retrieval/hybrid_index.py` | Add index metadata table (`embedder_id`, `dimension`, `schema_version`), stale-index check, and safe document deletion. |
| GAP-008 | Medium | M32 | `engine/src/testafterlife/ai/chains/grounded_qa.py`, `workflow.py` | Support explicit `RETROSPECTIVE_INVESTIGATION` vs `HISTORICAL_KNOWLEDGE_RECONSTRUCTION` modes. |
| GAP-009 | Low | M34 | `benchmarks/run_benchmarks.py` | Expand synthetic benchmark coverage to include merge, `NaN`, and conflicting-observation cases. |
| GAP-010 | Low | M36 | `docs/audit/FINAL_RELEASE_READINESS.md` | Publish final evidence-based release classification after full re-verification. |
