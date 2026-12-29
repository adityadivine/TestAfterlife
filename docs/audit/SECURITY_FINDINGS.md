# Security Findings (M25)

| ID | Severity | Area | Finding | Status |
|---|---|---|---|---|
| SEC-001 | Low | `engine/tests/unit/test_contracts_and_cli.py` | Cross-runtime parity test validates `packages/contracts/examples/repository-v1.json` identically in Pydantic v2 and Zod. | Resolved (M26) |
| SEC-002 | Info | `isolation/runner.py` | Live Docker execution against an untrusted repository has not been run end-to-end because no image pull was authorized. | Accepted (policy-gated) |
| SEC-003 | Low | `package-lock.json` | `npm install` reported 1 high severity transitive dev dependency advisory (`npm audit`). | Open (post-alpha dependency upgrade) |
| SEC-004 | Info | `ai/models/ollama.py` | Only loopback hosts are permitted by default; external hosts require explicit `allow_non_loopback=True`. | Mitigated by design |
| SEC-005 | Info | `api/app.py` | Loopback-only Host allowlist, constant-time Bearer token check, disabled Swagger/ReDoc. | Verified |
| SEC-006 | Info | `git/runner.py` | Hardened config disables hooks, fsmonitor, external diff, credential helper, file protocol; no `shell=True`. | Verified |
