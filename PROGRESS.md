# PROGRESS.md

- **Current Status:** All core 1.0 engineering milestones shipped (security clean with 0 npm advisories, Connected Mode & live JSON import wired, Tree-sitter JS/TS AST discovery, Playwright multi-viewport CI, real-world self-archaeology evaluation).
- **Latest Verified `main` Commit:** `bf9ccdd` (PR #66)
- **Live Static Site:** https://adityadivine.github.io/TestAfterlife/
- **Release Classification:** `V1_READY_WITH_OPTIONAL_LOCAL_AI` (live Docker isolation verified locally; optional Ollama/FAISS/LangGraph stack remains opt-in and never auto-downloads models)

## 1.0 Push (PRs #63–#67)
- `#63` — Upgraded `zod` (v4), `react-router-dom` (v7), `vite` (v8.4.6), `vitest` (v5.1.2), `@vitejs/plugin-react`, `jsdom`, and `@testing-library/jest-dom` (`npm audit --audit-level=moderate`: **0 vulnerabilities**); polished `#/` mobile demo title wrapping.
- `#64` — Wired Connected Mode (loopback only) on `#/settings` via `LocalEngineClient` (`listRepositories`, `getInvestigation`, in-memory Bearer token) and live v1 JSON bundle import on `#/library` with **Reset to demo**.
- `#65` — Upgraded `scripts/verify_web_playwright.mjs` to fail on console errors/overflow across 3 viewports × 7 routes and added `.github/workflows/playwright.yml`.
- `#66` — Replaced regex JS/TS adapter with real **Tree-sitter AST parsing** (`tree-sitter==0.27.0`, `tree-sitter-javascript==0.25.0`, `tree-sitter-typescript==0.23.2`, `js-treesitter-v2`); 65 Python tests passing.
- `#67` — Added exact HTTP URL logging and implicit `/favicon.ico` handling in `scripts/verify_web_playwright.mjs`, plus reproducible real-repo evaluation (`benchmarks/run_self_archaeology.py` → `benchmarks/results-self-archaeology.json`).

## Product & UI Overhaul (PRs #44–#62)
- `#44` — Enforced mandatory colour & anti-slop validator (`scripts/validate_colours.mjs`) in CI.
- `#45` — Added `#/docs` feature guide.
- `#46` — Complete light-default product website & neutral spreadsheet-style workspace rebuild (zero gradients, zero neon, zero shadows, zero pills, transparent borderless `.matrix-cell`), minimal geometric `BrandMark` & `favicon.svg`, smooth scroll-to-top logo, mobile responsiveness, footer GitHub & Gmail contact links.
- `#47` — Added LinkedIn footer link & global `Ctrl+B` (`⌘+B`) Light/Dark theme shortcut.
- `#48` — Added `Dark` / `Light` toggle button to the landing page navbar.
- `#49` — Fixed `HashRouter` section links (`Product`, `How it works`) using smooth `scrollIntoView` + fallback route.
- `#50` — Visually separated sidebar section headers (`Investigation`, `Experimentation`, `Workspace`) with dividers and child indentation.
- `#51` — Removed all em dashes from `apps/web/`.
- `#52` — Aligned landing Z-grid rows to a symmetric 50/50 column spine.
- `#53` — Added `#/about` and `#/contact` pages with maintainer details and pre-filled Gmail / default mail app form.
- `#54` — Eliminated mobile horizontal overflow (`440x956`) and restored navbar CTA button specificity.
- `#55` — Added corporate framing (`1px solid var(--border)`, `8px` radii), KPI dividers, table header bands, and refined typography.
- `#56` — Renamed `Contact` links to `Contact us`.
- `#57` — Kept one constant `PublicHeader` across every public and workspace route.
- `#58` — Redesigned `#/contact` into balanced two-card layout with one-click email `Copy` button.
- `#59` — Tightened spacing and widened desktop content frame (`1360px` public, full-width workspace).
- `#60` — Fixed all live UI audit findings (`ScrollToTop`, active nav underlines, `humanizeEnum()`, `CopyButton`, upgraded landing previews, richer `#/survival` Evidence Inspector, full-width directional SVG node cards in `#/genealogy`, semantic-text coloured diffs + search filter in `#/assertions`).
- `#61` — Applied tasteful slate-blue brand accent (`#365C82` light / `#92AFCB` dark) across CTAs, `BrandMark`, `favicon.svg`, active states, step rules, and KPI numbers.
- `#62` — Fixed `#/graveyard` `Category` clipping and detail heading mid-word wrap; synced `PROGRESS.md`.

## Earlier Engineering Milestones (M00–M37)
- M00–M26 (`#1`–`#28`): Monorepo, hardened Git history, syntax-aware test discovery, genealogy, assertion archaeology, graveyard, resurrection planning, isolated runner, survival matrix, local FastAPI API, React workbench, optional local AI foundation & hybrid RAG.
- M27–M36 (`#29`–`#38`): Comprehensive post-implementation audit, genealogy `TEST_MERGED` & `NaN`/`pytest.approx` fixes, approval replay/TOCTOU security tests, conflicting observation detection, stale-embedder checks, temporal query modes, `LocalEngineClient`, synthetic benchmarks, CLI `scan`/`serve`, final readiness assessment.
- M37 (`#39`): Live hardened Docker execution test, optional AI smoke workflow, Playwright verification script, `npm audit` breakdown.
