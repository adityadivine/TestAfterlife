# Canonical Data Contracts (`v1`)

All contracts live in `packages/contracts/schemas/*-v1.json` with shared examples in `packages/contracts/examples/` and TypeScript types in `packages/contracts/typescript/`.

## Contract List
- `repository-v1.json` — Repository identity, remote URL (validated), default branch, scan scope.
- `test-version-v1.json` — Single test occurrence at an exact commit (path, framework, qualified name, source range, digest, fingerprints, assertions, fixtures, markers, provenance).
- `test-lineage-v1.json` — Directed lineage graph linking historical test versions with explicit edge types and uncertainty.
- `assertion-v1.json` — Extracted assertion predicate, operator, operands, domain, and strength classification.
- `test-event-v1.json` — Historical transition event (`TEST_INTRODUCED`, `TEST_RENAMED`, `TEST_DELETED`, etc.) with before/after revisions and evidence IDs.
- `finding-v1.json` — Deletion, replacement, lost protection, or recommendation finding with epistemic classification.
- `transplantation-plan-v1.json` — Source/target revisions, mode (`exact`, `mechanical`, `assisted`), adaptations, missing components.
- `experiment-plan-v1.json` — Immutable execution specification with resource limits, network policy, image digest, and SHA-256 `plan_digest`.
- `experiment-result-v1.json` — Classified execution outcome (`PASS`, `ASSERTION_FAILURE`, `IMPORT_FAILURE`, etc.), raw log ref, timestamps.
- `survival-observation-v1.json` — Single `(lineage_id, revision_id)` cell state (never interpolated).
- `evidence-v1.json` — Stable evidence item with type, source, revision, timestamps (source vs observation), digest, provenance, and epistemic class.
- `investigation-v1.json` — Portable bundle referencing schema version, repository, versions, lineages, events, findings, experiments, survival observations, and evidence.

## Epistemic Classifications
`OBSERVED`, `DOCUMENTED`, `DETERMINISTIC_FINDING`, `EXPERIMENTAL_FINDING`, `STATIC_INFERENCE`, `HEURISTIC_MATCH`, `AI_INTERPRETATION`, `HYPOTHESIS`, `UNKNOWN`, `INCONCLUSIVE`.

## Validation Rules
- Canonical JSON serialization (`sort_keys=True`, UTF-8, compact separators) before SHA-256 hashing.
- Strict schema version checks, duplicate ID rejection, dangling reference checks, ISO-8601 UTC timestamps, URL scheme allowlist (`https://`, `http://`, local validated path), artifact size bounds.
- Python (Pydantic v2) and TypeScript (Zod) test suites validate the exact same fixture payloads.
