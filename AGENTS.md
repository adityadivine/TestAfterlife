# AGENTS.md — Engineering and Multi-Agent Guidelines

## Product Identity
- **Name:** TestAfterlife
- **Repository:** `https://github.com/adityadivine/TestAfterlife`
- **Mission:** Open-source software archaeology and historical test resurrection laboratory.
- **Tagline:** Deleted tests still have something to say.
- **Author:** Aditya Raj (`https://github.com/adityadivine`, `aditya.swe.work@gmail.com`)

## Architecture Summary
Monorepo combining:
- `engine/` — Python 3.12+ deterministic core (`testafterlife` package, `uv` managed), FastAPI loopback API, SQLite + content-addressed artifact storage, Docker/Podman isolated runner, optional local AI (`ollama`, `langchain`, `langgraph`, `sentence-transformers`, `faiss`, SQLite FTS5).
- `apps/web/` — React + TypeScript + Vite workbench supporting **Static mode** (GitHub Pages, synthetic demo + artifact import) and **Connected mode** (local FastAPI engine).
- `packages/contracts/` — Versioned JSON schemas (`*-v1.json`), example payloads, and shared TypeScript types validated identically in Python and TypeScript.
- `fixtures/` — Deterministic synthetic Git repositories and expected outcomes.
- `benchmarks/` — Evaluation datasets and performance scripts.
- `docs/` — Architecture, contracts, security, algorithms, experiments, research, AI, and audit documentation.

## Core Security Invariants
1. **No arbitrary host execution:** Never execute untrusted external repository code directly on the host. Fail closed if container isolation controls cannot be established.
2. **Approval-gated experiments:** Experiments execute only with an immutable plan digest explicitly approved by a human user. Modifying the plan invalidates approval. AI cannot grant approval.
3. **Hardened Git invocations:** Never interpolate untrusted inputs into shell strings. Use argument arrays, disable hooks/filters/external diffs, and reject unsafe paths/symlinks.
4. **No silent mutation:** Never silently modify investigated external repositories, never auto-restore patches into them, and never silently weaken historical assertions.
5. **Loopback-only API:** FastAPI binds to loopback with ephemeral session auth, Host validation, strict CORS, request size limits, and path validation.
6. **Zero mandatory paid infrastructure:** No paid LLM/embedding APIs, hosted vector DBs, or paid cloud services.
7. **Evidence integrity:** Never fabricate findings, execution results, coverage, mutation results, or citations. Keep synthetic data clearly labeled.

## Git and GitHub Workflow
1. **Never push directly to `main`.** Never force push `main`.
2. **Branch format:** `<type>/m<NN>-<short-description>` (e.g., `feat/m01-monorepo-foundation`).
3. **Commits:** Conventional Commits (`<type>(<scope>): <imperative description>`).
4. **PR title:** `<type>(<scope>): complete M<NN> <short description>`.
5. **PR body:** Summary, Changes, Acceptance Criteria, Verification, Security Considerations, Architecture & Documentation, Known Limitations, Screenshots (for frontend), Follow-up.
6. **Merge gate:** Squash merge via `gh pr merge --squash` with an explicit subject and body **only** when required CI checks on the exact current PR head pass, PR is mergeable, and docs/`PROGRESS.md` are updated.
7. **Continuous execution:** After squash merge, sync local `main`, delete the merged branch, and immediately start the next milestone branch.

## Coding Conventions
- Python: `ruff` (lint + format), `mypy` (strict where practical), `pytest`, Pydantic v2 contracts, Python 3.12+ (compatible with 3.13 local).
- TypeScript/React: strict TypeScript, ESLint, Vitest + React Testing Library, Playwright for browser verification, Zod for runtime validation.
- All JSON contracts are versioned (`v1`) and validated against canonical fixtures in both Python and TypeScript.

## Milestone Definition of Done
A milestone is done only when:
- Required production functionality is implemented (no placeholders represented as complete).
- Meaningful tests cover real execution paths.
- Local verification passes.
- Documentation and `PROGRESS.md` are updated.
- Required CI checks pass on the exact PR head.
- PR is squash merged and `main` is verified.
