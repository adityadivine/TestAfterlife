"""Live hardened Docker container execution test (zero auto-pull; uses local cached image)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from testafterlife.contracts.enums import ExecutionStatus, TransplantationMode
from testafterlife.contracts.models import ExperimentApproval, ExperimentPlan
from testafterlife.isolation.preflight import detect_container_runtime
from testafterlife.isolation.runner import execute_in_container

_LOCAL_IMAGE = "python:3.13-slim"


def _has_local_image(runtime: str, image: str) -> bool:
    proc = subprocess.run(
        [runtime, "image", "inspect", image],
        capture_output=True,
        text=True,
        timeout=10,
        shell=False,
        check=False,
    )
    return proc.returncode == 0


def test_live_hardened_docker_execution_and_assertion_failure(tmp_path: Path) -> None:
    preflight = detect_container_runtime()
    if not preflight.available or not preflight.runtime:
        pytest.skip("No responsive Docker/Podman daemon available.")
    if not _has_local_image(preflight.runtime, _LOCAL_IMAGE):
        pytest.skip(f"Local image {_LOCAL_IMAGE!r} not cached (refusing auto-pull).")

    # 1. Passing synthetic script inside locked-down container (--network=none, non-root, ro).
    pass_plan = ExperimentPlan(
        id="live-pass-1",
        repository_id="synthetic",
        test_version_id="tv-1",
        source_revision="c1",
        target_revision="c2",
        mode=TransplantationMode.EXACT,
        command=["python", "-c", "assert 2 + 2 == 4; print('CONTAINER_OK')"],
        container_image=_LOCAL_IMAGE,
        timeout_seconds=30,
    ).seal()
    pass_approval = ExperimentApproval(
        plan_id=pass_plan.id,
        plan_digest=pass_plan.plan_digest,
        approved_by="maintainer:local-test",
    )
    pass_res = execute_in_container(pass_plan, pass_approval, tmp_path)
    assert pass_res.status == ExecutionStatus.PASS
    assert "CONTAINER_OK" in pass_res.stdout_excerpt

    # 2. Assertion failure inside locked-down container is classified ASSERTION_FAILURE.
    fail_plan = ExperimentPlan(
        id="live-fail-1",
        repository_id="synthetic",
        test_version_id="tv-1",
        source_revision="c1",
        target_revision="c2",
        mode=TransplantationMode.EXACT,
        command=["python", "-c", "assert 1 == 2, 'historical mismatch'"],
        container_image=_LOCAL_IMAGE,
        timeout_seconds=30,
    ).seal()
    fail_approval = ExperimentApproval(
        plan_id=fail_plan.id,
        plan_digest=fail_plan.plan_digest,
        approved_by="maintainer:local-test",
    )
    fail_res = execute_in_container(fail_plan, fail_approval, tmp_path)
    assert fail_res.status == ExecutionStatus.ASSERTION_FAILURE
    assert "historical mismatch" in fail_res.stderr_excerpt
