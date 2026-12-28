# PROGRESS.md — Durable Execution Checkpoint

- **Current Milestone:** M03 — Framework detection and test discovery (complete, opening PR)
- **Current Branch:** `feat/m03-framework-discovery`
- **Latest Local Commit:** (pending commit)
- **Latest Known Remote Commit:** `a526978` (`origin/main`, M02 squash merge #3)
- **Open Pull Requests:** None
- **CI Status:** Green on M02

## Completed Work
- M00 squash merged (`#1`): research, architecture, ADRs, threat model, contracts, algorithms, experiment protocol.
- M01 squash merged (`#2`): monorepo foundation, `engine/`, `packages/contracts/`, `apps/web/`, CLI, CI.
- M02 squash merged (`#3`): hardened Git runner and bounded merge-aware history engine.
- M03: Python AST adapter (`pytest`, `unittest`, parameterized, skip/skipif/xfail, dynamic_unresolved flags, assertion & symbol extraction).
- M03: JS/TS structured adapter (`jest`, `vitest`, `node:test`, `.each/.skip/.todo`, snapshots, nested-paren assertion extraction).
- M03: Content-digest `DiscoveryCache` and candidate file filter.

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
