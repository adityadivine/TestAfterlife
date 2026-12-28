# Data Flow

1. **Acquisition:** Local path or validated remote URL is inspected via hardened Git CLI (no hooks/filters). Scope is chosen (`first-parent`, `full`, branch, tag, or revision range).
2. **Indexing & Parsing:** Changed test files per commit are retrieved directly from Git objects (`git show`), never from current working tree. Parsed outputs are cached by `(content_digest, parser_version)`.
3. **Lineage & Assertion Analysis:** Consecutive commit snapshots emit `TestEvent`s and build `TestLineage` graphs. Assertions are extracted and compared conservatively across versions.
4. **Graveyard & Replacements:** Confirmed/probable deletions are separated from renames/relocations and linked to documentary context (commit messages, diffs, PR metadata if present) and candidate replacements.
5. **Reconstruction & Compatibility:** For a selected historical test, exact source, imports, fixtures, helpers, and snapshots are recovered from the source commit and statically checked against the target revision.
6. **Approval-Gated Execution:** An immutable `ExperimentPlan` (with SHA-256 `plan_digest`) is created. A human explicitly approves the digest. The isolated runner executes inside a locked-down container and emits raw logs + classified `ExperimentResult`.
7. **Matrix & Protection:** Observations populate the `SurvivalMatrix` (untested cells stay `NOT_TESTED`). Optional coverage and bounded mutation deltas evaluate lost regression protection.
8. **Persistence & Export:** All entities and `EvidenceItem`s are stored transactionally in SQLite with large blobs deduplicated in CAS. Versioned investigation JSON exports can be reopened in Static mode (IndexedDB).
9. **Optional AI Retrieval:** Approved evidence chunks (excluding secrets and respecting historical timestamp cutoffs) are indexed into SQLite FTS5 and FAISS for LangChain/LangGraph workflows.
