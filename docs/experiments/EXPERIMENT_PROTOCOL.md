# Experiment Protocol

1. **Plan Creation:** Generate an immutable `ExperimentPlan` containing repository ID, test lineage/version ID, source revision, target revision, transplantation mode, adaptation digest, exact command array, pinned container image, environment allowlist, network policy (`none`), mounts, CPU/memory/PID/time limits, and SHA-256 `plan_digest`.
2. **Preflight:** Verify container runtime availability and required security flags (fail closed if missing). Verify workspace bounds and image availability without auto-pulling.
3. **Approval:** A human user explicitly approves the exact `plan_digest`. Any mutation invalidates approval. AI cannot approve.
4. **Execution:** Run inside the isolated container with bounded stdout/stderr capture, wall-clock timeout, cancellation support, and guaranteed cleanup.
5. **Classification:** Map outcome to precise statuses (`PASS`, `ASSERTION_FAILURE`, `COLLECTION_FAILURE`, `IMPORT_FAILURE`, `FIXTURE_FAILURE`, `SETUP_FAILURE`, `TEARDOWN_FAILURE`, `TARGET_API_UNAVAILABLE`, `DEPENDENCY_FAILURE`, `FRAMEWORK_FAILURE`, `TIMEOUT`, `RESOURCE_LIMIT`, `INFRASTRUCTURE_FAILURE`, `SKIPPED`, `EXPECTED_FAILURE`, `UNEXPECTED_PASS`, `FLAKY`, `CANCELLED`, `NOT_EXECUTED`, `UNKNOWN`).
6. **Evidence Recording:** Store both source revision date and experiment execution date separately. Never interpolate untested revisions.
