# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M02 — Repository history engine (complete, opening PR)
- **Current Branch:** `feat/m02-repository-history`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `733d0ec` (`origin/main`, M01 squash merge #2)
- **Open Pull Requests:** None
- **CI Status:** Configured & green on M01

## Completed Work
- M00 squash merged (`#1`): prior-art research, architecture, ADRs, threat model, execution isolation, contracts, algorithms, experiment protocol, release checklist.
- M01 squash merged (`#2`): monorepo foundation, `engine/`, `packages/contracts/`, `apps/web/`, CLI, CI.
- M02: Hardened Git runner (`git/runner.py`) with disabled hooks/filters/diff/creds, option & path traversal rejection, timeouts, zero working-tree mutation.
- M02: History service (`history/service.py`, `history/models.py`) with bounded traversal (`first_parent`, `full`, `branch`, `tag`, `range`), rename detection, shallow clone detection, exact historical file retrieval, commit graph (`networkx`).
- M02: Real Git integration tests (`tests/integration/test_git_history.py`).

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
