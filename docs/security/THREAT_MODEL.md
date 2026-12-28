# Security Threat Model

## Assets
- Host OS, filesystem, credentials, SSH keys, GitHub tokens.
- Investigated repositories (integrity: read-only, never mutated).
- Evidence integrity and reproducibility of historical findings.
- User browser sessions and local API authentication tokens.

## Threats & Mitigations

| Threat | Mitigation |
|---|---|
| Malicious Git hooks / filters / external diffs / credential helpers | Run Git with `-c core.hooksPath=/dev/null`, `-c core.fsmonitor=false`, `-c diff.external=`, `-c filter.*.clean=cat`, `-c filter.*.smudge=cat`, `-c credential.helper=`, `--no-ext-diff`, `--no-textconv`. |
| Shell injection via repo URLs, branch names, or test paths | Never use `shell=True`. Pass validated argument arrays; reject leading `-` options where ambiguous; validate URL schemes and revisions. |
| Symlink / path traversal in archived or reconstructed files | Resolve and verify all output paths stay strictly under the disposable workspace root; reject symlinks and `..` escapes. |
| Malicious historical tests / production code | Never execute on host. Use isolated Docker/Podman containers (non-root, `--cap-drop=ALL`, `--network=none`, `--pids-limit`, memory/CPU/timeout limits, `--read-only` rootfs where feasible). |
| Unapproved or tampered experiment execution | Require explicit human approval bound to immutable SHA-256 `plan_digest`. Reject execution if plan diverges or approval is missing/expired. AI cannot approve. |
| Container escape / Docker socket exposure | Never mount Docker socket or host credential directories. Fail closed if isolation controls cannot be enforced. |
| Local API unauthorized access / DNS rebinding / CSRF | Bind strictly to `127.0.0.1`. Require ephemeral random bearer token. Validate `Host` header and strict CORS origins. Enforce request size limits. |
| Secret leakage in logs, RAG, or exports | Exclude `.env`, private keys, credentials by default; redact secret patterns; omit local absolute paths and tokens from exported artifacts. |
| XSS / CSV formula injection in reports | Escape HTML rigorously, apply strict CSP with no inline scripts in HTML reports, neutralize leading `=`, `+`, `-`, `@` in CSV cells. |
| Prompt injection in historical tests / commit messages | Treat all indexed repository content as untrusted data. Enforce tool permissions and approval gates deterministically outside prompts. |
| Unsafe deserialization / corrupted imports | Parse JSON/SQLite strictly with size limits, schema validation, and integrity checks; never use `pickle` or `eval` on untrusted artifacts. |

## Residual Risks
- Container kernel-sharing risk compared to microVMs; documented clearly to users executing untrusted code.
- Host resource exhaustion if users manually approve very large experiment budgets.
