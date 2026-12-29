"""Security regression tests for approval-gated, fail-closed container isolation."""

from __future__ import annotations

from pathlib import Path

import pytest

from testafterlife.contracts.models import ExperimentApproval, ExperimentPlan
from testafterlife.isolation.preflight import (
    IsolationError,
    build_hardened_container_command,
    validate_plan_safety,
)
from testafterlife.isolation.runner import execute_in_container, verify_approval


def _plan() -> ExperimentPlan:
    return ExperimentPlan(
        id="exp-sec-1",
        repository_id="repo-1",
        test_version_id="tv-1",
        source_revision="aaa",
        target_revision="bbb",
        command=["pytest", "-q"],
        container_image="python:3.12-slim",
    ).seal()


def test_unapproved_execution_rejected(tmp_path: Path) -> None:
    plan = _plan()
    with pytest.raises(IsolationError, match="ExperimentApproval is required"):
        execute_in_container(plan, None, tmp_path)


def test_tampered_plan_invalidates_approval() -> None:
    plan = _plan()
    approval = ExperimentApproval(
        plan_id=plan.id,
        plan_digest=plan.plan_digest,
        approved_by="aditya",
    )
    verify_approval(plan, approval)

    # Modify plan after approval -> must fail.
    plan.command = ["sh", "-c", "id"]
    with pytest.raises(IsolationError, match="modified after sealing"):
        verify_approval(plan, approval)


def test_ai_cannot_approve_experiment() -> None:
    plan = _plan()
    ai_approval = ExperimentApproval(
        plan_id=plan.id,
        plan_digest=plan.plan_digest,
        approved_by="agent:langgraph",
    )
    with pytest.raises(IsolationError, match="AI/agents cannot grant"):
        verify_approval(plan, ai_approval)


def test_forbidden_mounts_and_network_rejected() -> None:
    bad_sock = _plan()
    bad_sock.mounts = ["/var/run/docker.sock:/var/run/docker.sock"]
    with pytest.raises(IsolationError, match="Forbidden mount"):
        validate_plan_safety(bad_sock)

    bad_net = _plan()
    bad_net.network_policy = "bridge"
    with pytest.raises(IsolationError, match="network"):
        validate_plan_safety(bad_net)


def test_hardened_container_flags_present(tmp_path: Path) -> None:
    plan = _plan()
    cmd = build_hardened_container_command("docker", plan, tmp_path)
    assert "--network=none" in cmd
    assert "--cap-drop=ALL" in cmd
    assert "--security-opt=no-new-privileges:true" in cmd
    assert "--user=65534:65534" in cmd
    assert "--read-only" in cmd
    assert f"--pids-limit={plan.pids_limit}" in cmd
    assert "--rm" in cmd


def test_cross_plan_approval_replay_and_image_swap_rejected() -> None:
    plan_a = _plan()
    plan_b = _plan()
    plan_b.id = "exp-sec-2"
    plan_b.repository_id = "other-repo"
    plan_b.seal()

    approval_a = ExperimentApproval(
        plan_id=plan_a.id,
        plan_digest=plan_a.plan_digest,
        approved_by="aditya",
    )
    # Replaying approval from plan_a against plan_b must fail.
    with pytest.raises(IsolationError, match="plan_id does not match"):
        verify_approval(plan_b, approval_a)

    # Swapping container image after sealing invalidates approval (TOCTOU guard).
    plan_a.container_image = "evil/image:latest"
    with pytest.raises(IsolationError, match="modified after sealing"):
        verify_approval(plan_a, approval_a)

    # Swapping resource limits after sealing invalidates approval.
    plan_c = _plan()
    approval_c = ExperimentApproval(
        plan_id=plan_c.id,
        plan_digest=plan_c.plan_digest,
        approved_by="aditya",
    )
    plan_c.memory_limit = "64g"
    with pytest.raises(IsolationError, match="modified after sealing"):
        verify_approval(plan_c, approval_c)
