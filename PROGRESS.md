# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M09 — Isolated execution engine (complete, opening PR)
- **Current Branch:** `feat/m09-isolated-execution`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `1e6d13c` (`origin/main`, M08 squash merge #9)
- **Open Pull Requests:** None
- **CI Status:** Green on M08

## Completed Work
- M00 (`#1`) through M08 (`#9`) squash merged to `main`.
- M09: Fail-closed Docker/Podman preflight and hardened command builder (`isolation/preflight.py`).
- M09: Approval-gated isolated experiment runner (`isolation/runner.py`) enforcing SHA-256 `plan_digest`, rejecting AI approvals, forbidden mounts, and network enabling, never falling back to host execution.
- M09: Security regression tests (`tests/security/test_isolation.py`).

## Remaining Work (M00)
- Complete architecture, contracts, security, algorithm, experiment, and release checklist docs.
- Commit, push `docs/m00-research-and-architecture`, open PR, verify, and squash merge.
- Immediately start M01 (`feat/m01-monorepo-foundation`).

## Environment Limitations
- `pnpm` is not installed globally on this Windows host (we will use `npm` workspaces or `npx pnpm` consistently across local and CI).
- `podman` is not installed; `docker` 29.10.2 is available and running.
- Local Python is 3.13.3; `uv` is available to manage environments.

## Uncommitted Changes
- M00 documentation files currently being created.

## Failed Verification Commands
- None.

## Known Blockers
- None.

## Exact Next Action
Write remaining M00 docs (`docs/architecture/*`, `docs/contracts/CONTRACTS.md`, `docs/security/*`, `docs/algorithms/*`, `docs/experiments/EXPERIMENT_PROTOCOL.md`, `docs/RELEASE_CHECKLIST.md`), commit, push, open PR, and squash merge M00.
