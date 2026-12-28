# System Architecture

## Overview
TestAfterlife is a local-first software archaeology and historical test resurrection laboratory organized as a monorepo.

```mermaid
flowchart LR
    Repo["Git Repository (Local / Public)"] --> History["History & Git Engine"]
    History --> Discovery["Framework Discovery & Parsers"]
    Discovery --> Genealogy["Test Genealogy Engine"]
    Discovery --> Assertions["Assertion Archaeology"]
    Genealogy --> Graveyard["Test Graveyard & Context"]
    Genealogy --> Replacements["Replacement Detection"]
    Assertions --> Graveyard
    Graveyard --> Reconstruct["Reconstruction & Compatibility"]
    Reconstruct --> Approval["Immutable Plan & Human Approval"]
    Approval --> Sandbox["Docker/Podman Isolated Runner"]
    Sandbox --> Survival["Survival Matrix & Transitions"]
    Sandbox --> Protection["Coverage & Mutation Delta"]
    Graveyard --> Recs["Restoration Recommendations"]
    Replacements --> Recs
    Survival --> Recs
    Protection --> Recs
    Recs --> Storage["SQLite + Content-Addressed Store"]
    Storage --> API["Loopback FastAPI + SSE"]
    API --> Web["React + Vite Workbench"]
    Storage --> Export["Versioned JSON / CSV / MD / HTML"]
    Export --> Static["GitHub Pages Static Mode"]
    Storage -. Optional .-> AI["Ollama + Hybrid RAG + LangChain + LangGraph"]
    AI -.-> API
```

## Subsystems
1. **Deterministic Core (`engine/src/testafterlife/`):**
   - `git/`, `repositories/`, `history/`: hardened Git subprocess wrapper, bounded traversal, commit graph, rename detection.
   - `parsing/`, `frameworks/`, `discovery/`, `fingerprints/`: syntax-aware Python AST and JS/TS parsers, pluggable adapters.
   - `genealogy/`, `deletion/`, `replacements/`: deterministic lineage graphs, event detection, deletion context, replacement ranking.
   - `assertions/`: extraction, structural fingerprinting, conservative predicate strength analysis.
   - `transplantation/`, `resurrection/`, `compatibility/`: source closure recovery, exact/mechanical/assisted adaptation, baseline verification.
   - `isolation/`, `execution/`: container preflight, fail-closed Docker/Podman execution, approval-gated plan verification.
   - `survival/`, `coverage/`, `mutation/`, `recommendations/`, `evidence/`, `reports/`: matrix builder, transition localizer, protection analysis, transparent recommendations, evidence provenance, safe exports.
   - `storage/`: SQLite schema + migrations + content-addressed artifact store (CAS).
   - `api/`, `cli/`: Typer CLI and loopback-only FastAPI with ephemeral auth and SSE.
2. **Optional Local AI (`engine/src/testafterlife/ai/`):**
   - Strictly decoupled via optional extra. Deterministic workflows run without it.
   - Uses Ollama, Sentence Transformers, FAISS, SQLite FTS5, LangChain, and LangGraph.
3. **Contracts (`packages/contracts/`):**
   - Versioned JSON schemas (`*-v1.json`) with canonical examples and shared TypeScript types.
4. **Frontend (`apps/web/`):**
   - React + TypeScript + Vite + React Router + Zod + IndexedDB.
   - **Static mode** (GitHub Pages): synthetic demo + imported investigation artifacts.
   - **Connected mode** (local API): live scanning, approvals, execution, and optional AI.

## Core Abstraction: Historical Test Lineage
A lineage tracks a behavioural expectation across commits as a directed graph:
`TEST_INTRODUCED → (MODIFIED | RENAMED | MOVED | SPLIT | MERGED | DISABLED | REENABLED | FRAMEWORK_MIGRATED | REPLACED) → TEST_DELETED → (REINTRODUCED | RESURRECTED)`.
Ambiguity is preserved explicitly rather than collapsed into false identity.
