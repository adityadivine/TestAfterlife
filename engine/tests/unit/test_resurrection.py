"""Unit tests for transplantation modes, adaptation tracking, and baseline classification."""

import pytest

from testafterlife.contracts.enums import ExecutionStatus, TransplantationMode
from testafterlife.resurrection.engine import (
    build_resurrection_experiment_plan,
    classify_baseline_outcome,
    create_transplantation_plan,
)
from testafterlife.transplantation.reconstruct import ReconstructedFile, ReconstructionArtifact


def _artifact() -> ReconstructionArtifact:
    src = "from old_billing import tax\n\ndef test_tax():\n    assert tax(100) == 10\n"
    return ReconstructionArtifact(
        id="rec-1",
        repository_id="repo-1",
        source_revision="c1",
        test_file_path="tests/test_billing.py",
        files=[
            ReconstructedFile(
                path="tests/test_billing.py",
                content=src,
                content_digest="sha256:abc",
                role="test",
            )
        ],
    ).seal()


def test_exact_and_mechanical_transplantation_preserve_assertions() -> None:
    art = _artifact()
    exact = create_transplantation_plan(art, target_revision="c2", mode=TransplantationMode.EXACT)
    assert exact.original_test_source == exact.adapted_test_source
    assert exact.assertions_modified is False

    mech = create_transplantation_plan(
        art,
        target_revision="c2",
        mode=TransplantationMode.MECHANICAL,
        import_rewrites={"old_billing": "new_billing"},
    )
    assert "from new_billing import tax" in mech.adapted_test_source
    assert "from old_billing import tax" in mech.original_test_source
    assert len(mech.adaptations) == 1
    assert mech.assertions_modified is False

    exp = build_resurrection_experiment_plan(
        mech,
        test_version_id="tv-1",
        command=["pytest", "tests/test_billing.py"],
        container_image="python:3.12-slim",
    )
    assert exp.plan_digest.startswith("sha256:")
    assert exp.network_policy == "none"


def test_assisted_mode_requires_explicit_approval() -> None:
    art = _artifact()
    with pytest.raises(ValueError, match="explicit user approval"):
        create_transplantation_plan(
            art,
            target_revision="c2",
            mode=TransplantationMode.ASSISTED,
            assisted_source="def test_tax():\n    assert True\n",
            assisted_approved=False,
        )

    approved = create_transplantation_plan(
        art,
        target_revision="c2",
        mode=TransplantationMode.ASSISTED,
        assisted_source="def test_tax():\n    assert True\n",
        assisted_approved=True,
    )
    assert approved.assertions_modified is True


def test_baseline_outcome_classification() -> None:
    assert classify_baseline_outcome(None) == "HISTORICAL_NOT_EXECUTED"
    assert classify_baseline_outcome(ExecutionStatus.PASS) == "HISTORICAL_PASS"
    assert (
        classify_baseline_outcome(ExecutionStatus.ASSERTION_FAILURE)
        == "HISTORICAL_ASSERTION_FAILURE"
    )
    assert (
        classify_baseline_outcome(ExecutionStatus.IMPORT_FAILURE)
        == "HISTORICAL_COLLECTION_FAILURE"
    )
