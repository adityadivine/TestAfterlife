"""Approval-gated, fail-closed isolated experiment runner."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

from testafterlife.contracts.enums import ExecutionStatus
from testafterlife.contracts.models import (
    ExperimentApproval,
    ExperimentPlan,
    ExperimentResult,
    sha256_digest,
)
from testafterlife.isolation.preflight import (
    IsolationError,
    build_hardened_container_command,
    detect_container_runtime,
    validate_plan_safety,
)

_MAX_OUTPUT_CHARS = 65_536


def verify_approval(plan: ExperimentPlan, approval: ExperimentApproval | None) -> None:
    """Enforce human approval bound to the exact immutable SHA-256 plan digest."""
    if approval is None:
        raise IsolationError("Execution blocked: explicit human ExperimentApproval is required.")
    if not approval.approved_by or not approval.approved_by.strip():
        raise IsolationError("Execution blocked: approval is missing approver identity.")
    approver_lower = approval.approved_by.strip().lower()
    if approver_lower.startswith(("ai:", "agent:", "bot:", "llm:")):
        raise IsolationError("Execution blocked: AI/agents cannot grant experiment approval.")
    if approval.plan_id != plan.id:
        raise IsolationError("Execution blocked: approval plan_id does not match plan.")
    current_digest = plan.compute_digest()
    if not plan.plan_digest or plan.plan_digest != current_digest:
        raise IsolationError("Execution blocked: experiment plan was modified after sealing.")
    if approval.plan_digest != current_digest:
        raise IsolationError("Execution blocked: approval digest does not match current plan.")


def execute_in_container(
    plan: ExperimentPlan,
    approval: ExperimentApproval | None,
    workspace_dir: Path,
    *,
    runtime_override: str | None = None,
) -> ExperimentResult:
    """Execute an approved ExperimentPlan inside a hardened container. Never runs on host."""
    verify_approval(plan, approval)
    validate_plan_safety(plan)

    if runtime_override is not None:
        runtime = runtime_override
    else:
        preflight = detect_container_runtime()
        if not preflight.available or not preflight.runtime:
            raise IsolationError(preflight.reason)
        runtime = preflight.runtime

    cmd = build_hardened_container_command(runtime, plan, workspace_dir)
    started = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=plan.timeout_seconds,
            shell=False,
            check=False,
        )
    except subprocess.TimeoutExpired:
        duration_ms = int((time.monotonic() - started) * 1000)
        return ExperimentResult(
            id=sha256_digest(f"res:{plan.id}:{plan.plan_digest}")[:23],
            plan_id=plan.id,
            plan_digest=plan.plan_digest,
            status=ExecutionStatus.TIMEOUT,
            duration_ms=duration_ms,
            stderr_excerpt=f"Container timed out after {plan.timeout_seconds}s.",
            isolation_backend=runtime,
        )
    except OSError as exc:
        return ExperimentResult(
            id=sha256_digest(f"res:{plan.id}:{plan.plan_digest}")[:23],
            plan_id=plan.id,
            plan_digest=plan.plan_digest,
            status=ExecutionStatus.INFRASTRUCTURE_FAILURE,
            stderr_excerpt=str(exc)[:_MAX_OUTPUT_CHARS],
            isolation_backend=runtime,
        )

    duration_ms = int((time.monotonic() - started) * 1000)
    stdout = (proc.stdout or "")[:_MAX_OUTPUT_CHARS]
    stderr = (proc.stderr or "")[:_MAX_OUTPUT_CHARS]
    status = (
        ExecutionStatus.PASS
        if proc.returncode == 0
        else _classify_exit(proc.returncode, stderr, stdout)
    )
    return ExperimentResult(
        id=sha256_digest(f"res:{plan.id}:{plan.plan_digest}")[:23],
        plan_id=plan.id,
        plan_digest=plan.plan_digest,
        status=status,
        exit_code=proc.returncode,
        duration_ms=duration_ms,
        stdout_excerpt=stdout,
        stderr_excerpt=stderr,
        isolation_backend=runtime,
    )


def _classify_exit(exit_code: int, stderr: str, stdout: str) -> ExecutionStatus:
    combined = f"{stdout}\n{stderr}".lower()
    if exit_code == 137:
        return ExecutionStatus.RESOURCE_LIMIT
    if "modulenotfounderror" in combined or "importerror" in combined:
        return ExecutionStatus.IMPORT_FAILURE
    if "assertionerror" in combined or "assert " in combined:
        return ExecutionStatus.ASSERTION_FAILURE
    if "collection error" in combined or "syntaxerror" in combined:
        return ExecutionStatus.COLLECTION_FAILURE
    if "fixture" in combined and "not found" in combined:
        return ExecutionStatus.FIXTURE_FAILURE
    if exit_code in {125, 126, 127}:
        return ExecutionStatus.INFRASTRUCTURE_FAILURE
    return ExecutionStatus.UNKNOWN
