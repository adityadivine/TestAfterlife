# Execution Isolation Specification

## Non-Negotiable Rules
1. **No host execution** of external repository code or historical tests.
2. **Fail closed:** if Docker (or verified Podman) is unavailable or required flags fail preflight, abort execution. Never fall back to host subprocesses.
3. **Approval required:** execution requires an `ExperimentApproval` matching the exact SHA-256 `plan_digest` of an immutable `ExperimentPlan`.

## Container Controls
- **User:** non-root UID/GID (`--user 65534:65534` or dedicated unprivileged UID).
- **Capabilities:** `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`.
- **Network:** `--network=none` by default.
- **Filesystem:** `--read-only` root filesystem with bounded `tmpfs` (`/tmp`) and disposable writable workspace mount only. No Docker socket, no host `$HOME`, no credential mounts.
- **Resource limits:** explicit `--cpus`, `--memory`, `--memory-swap`, `--pids-limit`, wall-clock timeout, stdout/stderr capture byte limit, and artifact size cap.
- **Image pinning:** prefer pinned digest references (`image@sha256:...`). Do not auto-pull large images without explicit approval.
- **Cleanup:** always remove disposable container and temporary workspace directories on completion, timeout, or cancellation.
