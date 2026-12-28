# Historical Test Reconstruction & Resurrection

## Reconstruction
Recover from the exact source commit (`git show`):
- Test function/class and imports.
- Local fixtures, setup/teardown, helper functions, snapshots, and test data files.
- Content digests, source ranges, missing components, and source license metadata.
- Never invent missing fixtures or expected values.

## Compatibility Analysis (Static)
Classify predicted target compatibility before execution:
`COMPATIBLE`, `COMPATIBLE_WITH_MECHANICAL_ADAPTATION`, `REQUIRES_MANUAL_ADAPTATION`, `MISSING_DEPENDENCIES`, `FRAMEWORK_INCOMPATIBLE`, `TARGET_API_REMOVED`, `SOURCE_INCOMPLETE`, `UNKNOWN`.
Static prediction is never treated as proof of execution outcome.

## Transplantation Modes
1. **Exact resurrection:** execute original historical test with zero modifications to assertions.
2. **Mechanical adaptation:** deterministic, logged updates to import paths, moved paths, or explicitly mapped symbol renames only.
3. **Assisted adaptation:** user/AI-proposed diff requiring explicit preview, approval, preservation of original source, and a distinct artifact identity.

Assertions are **never** silently weakened or altered to make a test pass.

## Historical Baseline Verification
Before interpreting a resurrected test against a newer revision, execute it against its original revision when feasible (`HISTORICAL_PASS`, `HISTORICAL_ASSERTION_FAILURE`, `HISTORICAL_COLLECTION_FAILURE`, `HISTORICAL_INFRASTRUCTURE_FAILURE`, `HISTORICAL_FLAKY`, `HISTORICAL_UNAVAILABLE`, `HISTORICAL_NOT_EXECUTED`).
