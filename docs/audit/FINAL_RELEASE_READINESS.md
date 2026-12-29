# Final Release Readiness Assessment (M36)

**Assessment Date:** 2026-12-29  
**Baseline:** `main` at `a4ef63e` (M00–M35, PRs `#1`–`#37` all squash-merged with green CI)  
**Live Static Site:** https://adityadivine.github.io/TestAfterlife/

## Release Classification
**`BETA_WITH_LIMITATIONS`**

We intentionally do **not** claim `PRODUCTION_READY` because optional live local AI inference (`ollama`, `sentence-transformers`, `faiss-cpu`, `langchain-core`, `langgraph`), live pinned container image execution, Playwright multi-viewport browser screenshots, and external OSS repository evaluation remain intentionally gated or deferred.

## Remediation Summary (M27–M35)
| Gap | Severity | Milestone | Status | Evidence |
|---|---|---|---|---|
| GAP-001 | High | M28 (`#30`) | Resolved | Many-to-one `TEST_MERGED` runs before 1-to-1 heuristic rename, preventing false rename + false deletion. |
| GAP-002 | High | M28 (`#30`) | Resolved | `NaN`, `isclose`, and `pytest.approx` classified `INCOMPARABLE`. |
| GAP-003 | High | M35 (`#37`) | Resolved | `testafterlife scan` and `testafterlife serve` CLI commands added and tested. |
| GAP-004 | High | M33 (`#35`) | Resolved | Loopback-only `LocalEngineClient` (`apps/web/src/lib/apiClient.ts`) with ephemeral in-memory Bearer token. |
| GAP-005 | Medium | M29 (`#31`) | Resolved | Cross-plan approval replay, image swap, and resource-limit TOCTOU tests verified. |
| GAP-006 | Medium | M30 (`#32`) | Resolved | Conflicting survival observations for the same `(lineage_id, revision)` surfaced as `FLAKY`. |
| GAP-007 | Medium | M31 (`#33`) | Resolved | `index_metadata` stale-embedder detection on reopen and `delete_evidence()` across SQLite + FTS5. |
| GAP-008 | Medium | M32 (`#34`) | Resolved | `RETROSPECTIVE_INVESTIGATION` vs `HISTORICAL_KNOWLEDGE_RECONSTRUCTION` query modes prevent temporal leakage. |
| GAP-009 | Low | M34 (`#36`) | Resolved | Synthetic benchmark suite expanded (`7/7` assertion cases, `69.29ms` recorded). |
| GAP-010 | Low | M36 | Resolved | This final release readiness report. |

## Remaining Honest Limitations
- Live `ollama` inference and downloaded `SentenceTransformers` weights remain opt-in (opt-in CI smoke workflow `.github/workflows/optional-ai-smoke.yml` verifies `[ai]` extra imports without pulling multi-GB model weights).
- **Live Docker execution is now verified locally** (`tests/integration/test_docker_live.py` passed in 1.79s on cached `python:3.13-slim`); CI skips cleanly when no local image is cached.
- Playwright multi-viewport screenshot script added (`scripts/verify_web_playwright.mjs`, 6 viewports); requires optional Playwright Chromium installation to generate PNGs.
- JS/TS discovery uses balanced-brace structured scanning rather than Tree-sitter bindings.
- `npm audit` advisories are in transitive dev/upstream packages requiring major version bumps (`vite@8`, `vitest@5`, `jsdom@29`) — tracked explicitly as `SEC-003`.
