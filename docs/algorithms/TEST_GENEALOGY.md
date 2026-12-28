# Test Genealogy Algorithm

## Objective
Reconstruct directed historical test lineages across commits while preserving ambiguity and preventing rename/relocation double-counting.

## Multi-Signal Bounded Matching
Between adjacent revisions `(R_prev, R_next)` in the selected history scope, generate candidate pairs using bounded indexes (never all-pairs over full history):
1. Exact `source_digest` match (unchanged or moved/renamed verbatim).
2. Normalized syntax fingerprint match (whitespace/comment/identifier-normalized AST digest).
3. Git rename mapping (`git diff --find-renames`).
4. Qualified name & file path match.
5. Assertion fingerprint overlap + referenced production symbols + fixture similarity.

## Event Emission Rules
- High-confidence 1:1 unchanged body with new name → `TEST_RENAMED` (not delete + add).
- High-confidence 1:1 unchanged body with new path → `TEST_MOVED` (not delete + add).
- 1 → many high overlap → `TEST_SPLIT` candidate.
- Many → 1 high overlap → `TEST_MERGED` candidate.
- Multiple competing matches → `AMBIGUOUS_CANDIDATE` (never collapsed into forced identity).
- Unmatched test in `R_prev` → `TEST_DELETED` (scoped strictly to the traversed branch/scope).
- Previously deleted test reappearing → `TEST_REINTRODUCED`.

## Provenance
Every edge records matching signals, detection method, and uncertainty. Matching scores are **heuristic ranking signals**, never calibrated probabilities.
