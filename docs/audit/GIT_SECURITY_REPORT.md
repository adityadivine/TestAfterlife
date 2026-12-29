# Git & Execution Security Report (M27)

## Verified Controls
- **Hardened Git Wrapper (`git/runner.py`):**
  - Uses `shell=False` with argument arrays exclusively.
  - Disables `core.hooksPath=/dev/null`, `core.fsmonitor=false`, `diff.external=`, `credential.helper=`, `protocol.file.allow=never`.
  - Sets `GIT_CONFIG_NOSYSTEM=1`, `GIT_TERMINAL_PROMPT=0`, `GIT_ATTR_NOSYSTEM=1`, `LC_ALL=C`.
  - Validates local paths, remote URLs (no `file://`, no embedded credentials), revisions (no leading `-`), and relative paths (no `..`, no absolute paths, no NUL bytes).
- **Container Isolation (`isolation/preflight.py`, `isolation/runner.py`):**
  - Fail-closed: aborts if Docker/Podman is unavailable; zero host execution fallback.
  - Enforces `--network=none`, `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`, `--user=65534:65534`, `--read-only`, bounded `tmpfs`, CPU/memory/PID/time limits.
  - Rejects `docker.sock`, `podman.sock`, `.ssh`, `.gnupg`, `.aws`, `.git-credentials` mounts.
  - Rejects AI/agent approvals (`ai:`, `agent:`, `bot:`, `llm:`) and tampered plan digests.
- **API Security (`api/app.py`):**
  - Loopback-only `Host` allowlist (DNS rebinding protection), constant-time Bearer token check, strict CORS, docs disabled.

## Follow-up Hardening (M29)
- Add explicit `repository_id` cross-investigation approval reuse test and regression coverage.
