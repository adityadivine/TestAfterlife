# Implementation Tasks

Detailed breakdown of executable tasks by milestone. Updated as milestones complete.

## M00 — Research and architecture
- [x] Inspect workspace, git remote, and local toolchain
- [x] Conduct prior-art web & literature research (`RESEARCH.md`)
- [x] Write `AGENTS.md`, `PLAN.md`, `PROGRESS.md`
- [ ] Write `docs/architecture/ARCHITECTURE.md`, `DATA_FLOW.md`, `DECISIONS.md`
- [ ] Write `docs/contracts/CONTRACTS.md`
- [ ] Write `docs/security/THREAT_MODEL.md`, `EXECUTION_ISOLATION.md`
- [ ] Write `docs/algorithms/TEST_DISCOVERY.md`, `TEST_GENEALOGY.md`, `ASSERTION_ANALYSIS.md`, `RESURRECTION.md`
- [ ] Write `docs/experiments/EXPERIMENT_PROTOCOL.md` and `docs/RELEASE_CHECKLIST.md`
- [ ] Commit, push, open PR, verify, and squash merge M00

## M01 — Monorepo foundation
- [ ] Scaffold `engine/` (Python + `uv` + Pydantic + Typer + pytest + ruff)
- [ ] Scaffold `apps/web/` (React + TypeScript + Vite + Vitest + ESLint)
- [ ] Scaffold `packages/contracts/` (JSON schemas v1 + examples + TS types)
- [ ] Scaffold `fixtures/`, `benchmarks/`, `scripts/`
- [ ] Add `LICENSE` (MIT), `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `THIRD_PARTY_NOTICES.md`
- [ ] Add GitHub Actions CI workflows & PR/issue templates

## M02 — Repository history engine
- [ ] Hardened Git wrapper (arg arrays, hooks/filters/diff disabled, timeouts)
- [ ] Repo validation, local/remote acquisition, bounded traversal, commit graph
- [ ] Scopes (first-parent, full, branch, tag, range), rename detection, historical source retrieval
- [ ] Synthetic Git integration tests

## M03–M15 — Deterministic engine, storage & local API
- [ ] M03: Framework adapters (pytest, unittest, jest, vitest, node:test)
- [ ] M04: Test event detection & lineage graph engine
- [ ] M05: Assertion archaeology & conservative strength classifier
- [ ] M06: Test graveyard, deletion context, disablement observatory, snapshot history
- [ ] M07: Multi-signal replacement candidate detection
- [ ] M08: Historical test reconstruction & compatibility analysis
- [ ] M09: Docker/Podman isolated execution engine + approval protocol
- [ ] M10: Test transplantation, resurrection & baseline verification
- [ ] M11: Behavioural survival matrix & transition localization
- [ ] M12: Lost regression protection (coverage diff + bounded mutation)
- [ ] M13: Restoration recommendations, patch export & reports
- [ ] M14: SQLite persistence, migrations, CAS & contract parity
- [ ] M15: Loopback FastAPI server, auth, job queue & SSE

## M16–M17 — Frontend workbench
- [ ] M16: Static/connected modes, landing, observatory, graveyard, genealogy, library
- [ ] M17: Assertions, survival matrix, resurrection lab, replacements, protection, recommendations, monitor, evidence, reports

## M18–M22 — Optional local AI layer
- [ ] M18: Ollama, Sentence Transformers, FAISS, capability diagnostics
- [ ] M19: Evidence ingestion, hybrid RAG (FAISS + FTS5 + RRF), historical cutoffs
- [ ] M20: LangChain grounded QA & explanation chains, citation validation
- [ ] M21: LangGraph investigations, SQLite checkpoints, approval pauses
- [ ] M22: Complete React AI workspace

## M23–M26 — Evaluation, hardening, audit & release
- [ ] M23: Labeled evaluation benchmarks & performance measurements
- [ ] M24: Security, perf, a11y, browser, license, Pages, README hardening
- [ ] M25: Independent comprehensive audit (`docs/audit/*`)
- [ ] M26: Remediation, final verification & release readiness
