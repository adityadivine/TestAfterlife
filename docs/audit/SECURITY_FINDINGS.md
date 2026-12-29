# Security Findings (M25)

| ID | Severity | Area | Finding | Status |
|---|---|---|---|---|
| SEC-001 | Low | `engine/tests/unit/test_contracts_and_cli.py` | Cross-runtime parity test validates `packages/contracts/examples/repository-v1.json` identically in Pydantic v2 and Zod. | Resolved (M26) |
| SEC-002 | Info | `isolation/runner.py` | Verified live against locally cached `python:3.13-slim` (`tests/integration/test_docker_live.py`, 1.79s): PASS and `ASSERTION_FAILURE` both classified accurately under `--network=none --cap-drop=ALL --user=65534:65534 --read-only`. | Verified (M37) |
| SEC-003 | Low | `package-lock.json` | `npm audit` advisories are in dev-only/transitive packages (`vitest`, `vite`, `jsdom`, `parse5`, `react-router`) whose upstream fixes require major breaking version bumps (`vite@8`, `vitest@5`, `jsdom@29`). Tracked explicitly rather than forced. | Documented (M37) |
| SEC-004 | Info | `ai/models/ollama.py` | Only loopback hosts are permitted by default; external hosts require explicit `allow_non_loopback=True`. | Mitigated by design |
| SEC-005 | Info | `api/app.py` | Loopback-only Host allowlist, constant-time Bearer token check, disabled Swagger/ReDoc. | Verified |
| SEC-006 | Info | `git/runner.py` | Hardened config disables hooks, fsmonitor, external diff, credential helper, file protocol; no `shell=True`. | Verified |
