# Requirements Traceability Matrix (M25)

Status legend: `VERIFIED_COMPLETE`, `IMPLEMENTED_UNVERIFIED`, `PARTIALLY_IMPLEMENTED`, `ENVIRONMENT_BLOCKED`, `INTENTIONALLY_DEFERRED`.

| Area | Status | Primary Evidence | Honest Notes |
|---|---|---|---|
| Prior-art research & differentiation | `VERIFIED_COMPLETE` | `RESEARCH.md` | Search queries, sources, competitor matrix, limitations documented. |
| Monorepo, contracts, CI | `VERIFIED_COMPLETE` | `package.json`, `engine/pyproject.toml`, `.github/workflows/ci.yml` | Python + Web/Contracts CI green on PRs #2–#26. |
| Hardened Git & history engine | `VERIFIED_COMPLETE` | `engine/src/testafterlife/git/`, `history/`, `tests/integration/test_git_history.py` | Real Git integration tests incl. branch deletion & rename detection. |
| Framework discovery (Py & JS/TS) | `PARTIALLY_IMPLEMENTED` | `discovery/python_adapter.py`, `discovery/js_adapter.py` | Python uses `ast`; JS/TS uses balanced-brace structured scanner (Tree-sitter upgrade deferred). |
| Test genealogy | `VERIFIED_COMPLETE` | `genealogy/service.py`, `tests/unit/test_genealogy.py` | Renames, moves, splits, disable/reenable, reintroduction, ambiguity preserved. |
| Assertion archaeology | `VERIFIED_COMPLETE` | `assertions/analyzer.py`, `tests/unit/test_assertions.py` | Numeric, len, string, exception hierarchy, JS `==` vs `===`. |
| Graveyard, context, disablement, snapshots | `VERIFIED_COMPLETE` | `deletion/graveyard.py`, `tests/unit/test_graveyard.py` | Generic cleanup messages separated from documented reasons. |
| Replacement detection | `VERIFIED_COMPLETE` | `replacements/detector.py`, `tests/unit/test_replacements.py` | Documented, exact structural, heuristic; no false equivalence claims. |
| Reconstruction & compatibility | `VERIFIED_COMPLETE` | `transplantation/reconstruct.py`, `compatibility/analyzer.py` | Real Git integration test verifying removed API & missing helpers. |
| Isolated execution & approval | `PARTIALLY_IMPLEMENTED` | `isolation/preflight.py`, `isolation/runner.py`, `tests/security/test_isolation.py` | Approval/tamper/AI/mount/flag checks verified; live container run not executed without approved image pull. |
| Resurrection & transplantation | `VERIFIED_COMPLETE` | `resurrection/engine.py`, `tests/unit/test_resurrection.py` | EXACT, MECHANICAL, approval-gated ASSISTED modes + baseline mapping. |
| Survival matrix & transitions | `VERIFIED_COMPLETE` | `survival/matrix.py`, `tests/unit/test_survival.py` | Untested cells never interpolated; non-monotonic transitions detected. |
| Coverage & mutation delta | `VERIFIED_COMPLETE` | `coverage/delta.py`, `mutation/delta.py`, `tests/unit/test_protection.py` | Live `coverage.py`/`mutmut` container orchestration deferred. |
| Recommendations & safe exports | `VERIFIED_COMPLETE` | `recommendations/engine.py`, `reports/exporters.py` | XSS & CSV formula-injection neutralization verified. |
| SQLite + CAS storage | `VERIFIED_COMPLETE` | `storage/sqlite_store.py`, `storage/cas.py` | Migrations, WAL, FKs, quota, tamper detection verified. |
| Loopback FastAPI + SSE | `VERIFIED_COMPLETE` | `api/app.py`, `tests/integration/test_api.py` | Bearer auth, Host guard, CORS, cancel, SSE sequence IDs verified. |
| Static GitHub Pages workbench | `VERIFIED_COMPLETE` | `apps/web/`, `.github/workflows/pages.yml` | Deployed live at https://adityadivine.github.io/TestAfterlife/. |
| Connected-mode live API wiring | `INTENTIONALLY_DEFERRED` | `apps/web/src/app/App.tsx` | Static mode + JSON export/import shipped; live loopback API fetch client planned next. |
| Ollama HTTP provider | `IMPLEMENTED_UNVERIFIED` | `ai/models/ollama.py` | Loopback guard verified; live inference requires local Ollama + model. |
| Hybrid RAG (FTS5 + vector + RRF) | `VERIFIED_COMPLETE` | `ai/retrieval/hybrid_index.py`, `tests/unit/test_hybrid_rag.py` | Uses non-semantic hash embedder by default; SentenceTransformers/FAISS optional. |
| LangChain / LangGraph extras | `PARTIALLY_IMPLEMENTED` | `ai/chains/grounded_qa.py`, `ai/agents/workflow.py` | Production citation validator & checkpointed workflow runner shipped; optional `langchain-core`/`langgraph` adapters deferred to `[ai]` extra. |
| Synthetic benchmarks | `VERIFIED_COMPLETE` | `benchmarks/run_benchmarks.py`, `benchmarks/results-synthetic.json` | Real 69.86ms run recorded; labeled synthetic only. |
| Playwright viewport screenshots & ESLint | `ENVIRONMENT_BLOCKED` | `apps/web/package.json` | Typecheck/build/Vitest verified; Playwright & ESLint config expansion pending. |
