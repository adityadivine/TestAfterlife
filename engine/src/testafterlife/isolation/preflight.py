"""Container runtime preflight and hardened command construction."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from pydantic import BaseModel

from testafterlife.contracts.models import ExperimentPlan

_FORBIDDEN_MOUNT_SUBSTRINGS = (
    "docker.sock",
    "podman.sock",
    ".ssh",
    ".gnupg",
    ".aws",
    ".git-credentials",
)


class IsolationError(RuntimeError):
    """Raised when required container isolation controls cannot be established."""


class PreflightReport(BaseModel):
    runtime: str | None = None
    available: bool = False
    version: str | None = None
    reason: str = ""


def detect_container_runtime() -> PreflightReport:
    """Detect Docker or Podman without falling back to host execution."""
    for candidate in ("docker", "podman"):
        path = shutil.which(candidate)
        if not path:
            continue
        try:
            proc = subprocess.run(
                [candidate, "version", "--format", "{{.Server.Version}}"],
                capture_output=True,
                text=True,
                timeout=10,
                shell=False,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return PreflightReport(
                    runtime=candidate,
                    available=True,
                    version=proc.stdout.strip(),
                    reason="Container runtime responsive.",
                )
        except (OSError, subprocess.TimeoutExpired):
            continue
    return PreflightReport(
        runtime=None,
        available=False,
        reason="No responsive Docker or Podman daemon available; failing closed.",
    )


def validate_plan_safety(plan: ExperimentPlan) -> None:
    """Reject dangerous container configurations before launch."""
    if plan.network_policy != "none":
        raise IsolationError(
            f"Unsupported network_policy {plan.network_policy!r}; network must be 'none'."
        )
    for mount in plan.mounts:
        lower = mount.lower()
        for forbidden in _FORBIDDEN_MOUNT_SUBSTRINGS:
            if forbidden in lower:
                raise IsolationError(f"Forbidden mount path rejected: {mount!r}")
    if not plan.command:
        raise IsolationError("Experiment plan command must not be empty.")
    if plan.timeout_seconds < 1 or plan.timeout_seconds > 3600:
        raise IsolationError("timeout_seconds must be within [1, 3600].")
    if plan.pids_limit < 1 or plan.pids_limit > 4096:
        raise IsolationError("pids_limit must be within [1, 4096].")


def build_hardened_container_command(
    runtime: str,
    plan: ExperimentPlan,
    workspace_dir: Path,
) -> list[str]:
    """Build a locked-down Docker/Podman argument array."""
    validate_plan_safety(plan)
    ws = str(workspace_dir.resolve())
    cmd = [
        runtime,
        "run",
        "--rm",
        "--init",
        "--network=none",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges:true",
        "--user=65534:65534",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=64m",
        f"--cpus={plan.cpu_limit}",
        f"--memory={plan.memory_limit}",
        f"--memory-swap={plan.memory_limit}",
        f"--pids-limit={plan.pids_limit}",
        "-v",
        f"{ws}:/workspace:rw",
        "-w",
        "/workspace",
        plan.container_image,
        *plan.command,
    ]
    return cmd
