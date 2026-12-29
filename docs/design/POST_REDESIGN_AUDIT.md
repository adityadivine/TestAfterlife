# Post-Redesign Visual & UX Audit

**Audit Date:** 2026-12-29  
**Audited Baseline:** `main` at `4ce5a6b` (deployed at https://adityadivine.github.io/TestAfterlife/)

## Confirmed Deficiencies

| ID | Route | Source Files | Severity | Deficiency | Proposed Remediation |
|---|---|---|---|---|---|
| UI-001 | All | `apps/web/src/styles/global.css` | High | Typography too small across UI (nav `0.88rem`, table `0.86rem`, badges `0.74rem`, headers cramped). | Establish readable type scale (`48–56px` hero, `28–32px` page titles, `18px` section headings, `14.5px` body, `13.5px` table/nav, `12px` meta). |
| UI-002 | All | `apps/web/src/styles/global.css`, `App.tsx` | High | Layout leaves excessive unused horizontal desktop viewport (`max-width: 1180px` with sparse 2-card content). | Use full available workspace width for dense analytical views (Survival Matrix, Graveyard, Genealogy, Assertions) and split master-detail inspectors. |
| UI-003 | All | `apps/web/src/app/App.tsx` | High | Tiny text-only brand, no recognizable product symbol, generic blue accent, monotonous dark surfaces. | Create original geometric SVG lineage-trace brand mark, favicon, grouped navigation, and warm-graphite + amber-copper palette with dedicated light & dark themes. |
| UI-004 | `/` | `apps/web/src/app/App.tsx` | High | Landing/Overview shows 2 bare cards + oversized CLI block instead of a compelling editorial introduction or interactive historical showcase. | Build dedicated editorial landing page (`/`) with interactive lifecycle showcase and move CLI setup to Settings; build rich investigation Overview (`/overview`). |
| UI-005 | `/survival` | `apps/web/src/app/App.tsx` | Critical (UX) | Survival Matrix looks like a plain HTML table with giant colored rectangles and unexplained `API-` / `FIX-` abbreviations; no persistent evidence inspector. | Redesign as compact analytical matrix with symbols + clear status labels (`Pass`, `Assert fail`, `API removed`, `Fixture error`, `Untested`), filters, legend, and persistent right-hand Evidence Inspector panel. |
| UI-006 | `/graveyard` | `apps/web/src/app/App.tsx` | High | Flat table with no inline source/context inspector pane. | Upgrade to master-detail catalogue with search, framework filter, and right-hand historical test inspector. |
| UI-007 | `/genealogy` | `apps/web/src/app/App.tsx` | High | Plain table only; lacks visual lineage flow showing renames, splits, and ambiguity. | Add clean SVG lineage flow diagram above accessible edge table, distinguishing confirmed vs ambiguous edges. |
| UI-008 | `/assertions` | `apps/web/src/app/App.tsx` | Medium | Plain text cells rather than side-by-side assertion diff viewer. | Upgrade to styled monospace before/after diff blocks with conservative domain rationale. |
| UI-009 | All | `apps/web/src/app/App.tsx` | Medium | Oversized static-mode banner steals vertical space; no theme toggle. | Integrate provenance/mode status cleanly into the workspace header while keeping synthetic data unmistakable; add working Light/Dark theme toggle. |
