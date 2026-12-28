# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M04 — Historical test genealogy (complete, opening PR)
- **Current Branch:** `feat/m04-test-genealogy`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `8cd3243` (`origin/main`, M03 squash merge #4)
- **Open Pull Requests:** None
- **CI Status:** Green on M03

## Completed Work
- M00 (`#1`), M01 (`#2`), M02 (`#3`), M03 (`#4`) squash merged to `main`.
- M04: Deterministic multi-signal test genealogy engine (`genealogy/service.py`) supporting exact matches, Git file renames, normalized digest renames/moves, splits, disable/reenable, assertion added/removed, deletions, reintroductions, and ambiguity preservation.
- M04: Unit tests (`tests/unit/test_genealogy.py`).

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
