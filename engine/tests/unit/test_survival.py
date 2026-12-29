"""Unit tests for survival matrix integrity and non-monotonic transition localization."""

from testafterlife.contracts.enums import ExecutionStatus
from testafterlife.contracts.models import SurvivalObservation
from testafterlife.survival.matrix import build_survival_matrix, localize_transitions


def test_untested_cells_never_interpolated() -> None:
    obs = [
        SurvivalObservation(
            id="o1", lineage_id="lin-1", revision="v1", status=ExecutionStatus.PASS
        ),
        SurvivalObservation(
            id="o2", lineage_id="lin-1", revision="v3", status=ExecutionStatus.PASS
        ),
    ]
    matrix = build_survival_matrix(["lin-1"], ["v1", "v2", "v3"], obs)
    row = matrix.rows[0]
    assert row.cells["v1"].status == ExecutionStatus.PASS
    assert row.cells["v2"].status == ExecutionStatus.NOT_EXECUTED
    assert row.cells["v2"].is_interpolated is False
    assert row.cells["v3"].status == ExecutionStatus.PASS


def test_non_monotonic_transitions_and_intervals() -> None:
    obs = [
        SurvivalObservation(
            id="o1", lineage_id="lin-1", revision="v1", status=ExecutionStatus.PASS
        ),
        SurvivalObservation(
            id="o2", lineage_id="lin-1", revision="v2", status=ExecutionStatus.ASSERTION_FAILURE
        ),
        SurvivalObservation(
            id="o3", lineage_id="lin-1", revision="v3", status=ExecutionStatus.NOT_EXECUTED
        ),
        SurvivalObservation(
            id="o4", lineage_id="lin-1", revision="v4", status=ExecutionStatus.PASS
        ),
    ]
    matrix = build_survival_matrix(["lin-1"], ["v1", "v2", "v3", "v4"], obs)
    transitions = localize_transitions("lin-1", matrix.revisions, matrix.rows[0].cells)
    assert len(transitions) == 2
    assert transitions[0].classification == "EXACT_ADJACENT_TRANSITION"
    assert transitions[1].classification == "CANDIDATE_INTERVAL"
    assert all(t.is_non_monotonic for t in transitions)


def test_conflicting_observations_become_flaky() -> None:
    obs = [
        SurvivalObservation(
            id="o1", lineage_id="lin-1", revision="v1", status=ExecutionStatus.PASS
        ),
        SurvivalObservation(
            id="o2", lineage_id="lin-1", revision="v1", status=ExecutionStatus.ASSERTION_FAILURE
        ),
    ]
    matrix = build_survival_matrix(["lin-1"], ["v1"], obs)
    assert matrix.rows[0].cells["v1"].status == ExecutionStatus.FLAKY
    assert matrix.rows[0].cells["v1"].is_interpolated is False
