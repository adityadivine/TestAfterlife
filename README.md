# TestAfterlife

> Deleted tests still have something to say.

An open-source software archaeology and historical test resurrection laboratory that investigates the behavioural expectations software has lost, preserved, or transformed throughout its lifetime.

**Live Static Workbench (GitHub Pages):** https://adityadivine.github.io/TestAfterlife/  
*(Runs in clearly labeled Static Mode with Synthetic Demo Data — zero untrusted code is executed in the browser.)*

## Architecture

```mermaid
flowchart LR
    Repo["Git Repository"] --> History["Hardened Git & History (M02)"]
    History --> Discovery["Python/JS Test Discovery (M03)"]
    Discovery --> Genealogy["Test Genealogy (M04)"]
    Discovery --> Assertions["Assertion Archaeology (M05)"]
    Genealogy --> Graveyard["Graveyard & Context (M06)"]
    Genealogy --> Replacements["Replacement Detection (M07)"]
    Graveyard --> Reconstruct["Reconstruction & Compat (M08)"]
    Reconstruct --> Isolation["Approval-Gated Containers (M09–M10)"]
    Isolation --> Survival["Survival Matrix (M11)"]
    Isolation --> Protection["Coverage & Mutation Delta (M12)"]
    Graveyard --> Recs["Recommendations & Safe Reports (M13)"]
    Recs --> Storage["SQLite + CAS (M14)"]
    Storage --> API["Loopback FastAPI + SSE (M15)"]
    API --> Web["React + Vite Workbench (M16–M17, M22)"]
    Storage -. Optional .-> AI["Ollama + FTS5/Vector RAG + Workflows (M18–M21)"]
```

## Quick Start

### Python Engine & CLI
```bash
cd engine
uv sync --extra dev
uv run testafterlife version
uv run testafterlife doctor
uv run testafterlife doctor --json
```

### Run Verification Suites
```bash
# Python engine (lint, typecheck, unit/integration/security tests)
cd engine
uv run ruff check src tests
uv run mypy src
uv run pytest

# Shared contracts & React workbench
npm ci
npm run typecheck
npm run build
npm run test

# Reproducible synthetic benchmarks
cd engine
uv run python ../benchmarks/run_benchmarks.py
```

## Key Capabilities Implemented
- **Hardened Git & bounded history traversal** (`engine/src/testafterlife/git/`, `history/`): disabled hooks/filters/external diffs/credentials, option/traversal rejection, rename detection, shallow-clone flags, exact object retrieval (`git show`).
- **Syntax-aware test discovery** (`discovery/`): Python `ast` (`pytest`, `unittest`, `parametrize`, `skip`/`xfail`, dynamic flags) and JS/TS structured discovery (`jest`, `vitest`, `node:test`, snapshots) with content-digest caching.
- **Historical test genealogy** (`genealogy/`): multi-signal lineage graphs, rename/move deduplication, splits, disable/reenable, deletions, reintroductions, and preserved ambiguity.
- **Assertion archaeology** (`assertions/`): conservative predicate strength comparisons (numeric intervals, collection length, string containment, Python exception hierarchy, JS loose vs strict equality incomparability).
- **Test graveyard, replacements & reconstruction** (`deletion/`, `replacements/`, `transplantation/`, `compatibility/`).
- **Fail-closed isolated execution & resurrection** (`isolation/`, `resurrection/`): Docker/Podman preflight, `--network=none`, `--cap-drop=ALL`, `no-new-privileges`, non-root, read-only rootfs, SHA-256 `plan_digest` approval enforcement rejecting AI approvals.
- **Behavioural survival matrix & lost protection** (`survival/`, `coverage/`, `mutation/`): untested cells never interpolated, non-monotonic transition localization, revision-checked coverage delta, budgeted mutation delta.
- **Recommendations & safe exports** (`recommendations/`, `reports/`): transparent positive/negative signals, `DO NOT AUTO-APPLY` unified diff patches, formula-injection-safe CSV, XSS-safe strict-CSP HTML.
- **Storage & loopback API** (`storage/`, `api/`): SQLite migrations + WAL + foreign keys, SHA-256 CAS with byte quotas, authenticated loopback FastAPI with `Host` guard and SSE streaming.
- **Frontend workbench** (`apps/web/`): HashRouter React/Vite app deployed on GitHub Pages (Overview, Observatory, Test Graveyard, Genealogy, Assertions, Survival Matrix, Resurrection Lab, Recommendations, Library, optional AI Assistant, Settings).
- **Optional local AI layer** (`ai/`): loopback-only Ollama HTTP client, non-semantic hash embedder fallback, SQLite FTS5 + vector RRF hybrid RAG with secret redaction and strict historical cutoffs, deterministic citation validator, and bounded checkpointed workflows pausing for human approval.

## Security Model & Limitations
- External repositories and historical tests are treated as untrusted inputs.
- No mandatory recurring paid infrastructure (zero paid LLM/embedding APIs, hosted vector DBs, or paid cloud runners).
- Live Ollama inference, `SentenceTransformers`/`FAISS`, `langchain-core`, and `langgraph` remain optional `[ai]` features and are **not** exercised in required CI.
- Live pinned container image pulls and end-to-end execution of external repositories are never performed automatically without explicit user approval.
- See [docs/security/THREAT_MODEL.md](docs/security/THREAT_MODEL.md), [docs/security/EXECUTION_ISOLATION.md](docs/security/EXECUTION_ISOLATION.md), and `docs/audit/` (M25) for full details.

## License
Original TestAfterlife code is released under the [MIT License](LICENSE). Recovered external historical tests retain their respective original licenses and are never automatically relicensed under MIT.

## Author
Aditya Raj — [GitHub](https://github.com/adityadivine) · [aditya.swe.work@gmail.com](mailto:aditya.swe.work@gmail.com)
