# Scientific Validity Report (M27)

## Strengths Verified
- **Rename vs Deletion:** `genealogy/service.py` matches exact `qualified_name`, Git file renames, and normalized body digests before emitting `TEST_DELETED`, preventing rename double-counting.
- **Ambiguity Preservation:** Duplicate normalized-body candidates are marked `ambiguous=True` with `EpistemicClass.HEURISTIC_MATCH`.
- **Documentary vs Inferred Split:** `deletion/graveyard.py` marks generic `"chore: cleanup tests"` messages as `DOCUMENTED_UNCATEGORIZED` rather than inventing redundancy claims.
- **Untested Matrix Cells:** `survival/matrix.py` fills missing cells with `NOT_EXECUTED` (`is_interpolated=False`) and supports non-monotonic transitions (`PASS -> FAIL -> PASS`).
- **JS Equality Semantics:** `assertions/analyzer.py` explicitly classifies `===` vs `==` as `INCOMPARABLE`.
- **Baseline Separation:** `resurrection/engine.py` classifies historical baselines independently of target executions.

## Gaps Identified for Remediation
- **GAP-001 (M28):** Many-to-one test consolidations (`TEST_MERGED`) are not yet emitted.
- **GAP-002 (M28):** `NaN` numeric comparisons and floating-point tolerance changes need explicit conservative guards (`INCOMPARABLE` / `UNKNOWN`).
- **GAP-006 (M30):** Duplicate/conflicting observations for the same `(lineage_id, revision)` are silently overwritten by dict comprehension in `build_survival_matrix`.
- **GAP-008 (M32):** Explicit `HISTORICAL_KNOWLEDGE_RECONSTRUCTION` vs `RETROSPECTIVE_INVESTIGATION` modes needed in RAG/QA workflows.
