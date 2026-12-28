"""Unit tests for coverage differential and bounded mutation delta analysis."""

import pytest

from testafterlife.coverage.delta import CoverageSnapshot, compare_coverage
from testafterlife.mutation.delta import MutantObservation, analyze_mutation_delta


def test_coverage_delta_and_revision_guard() -> None:
    cur = CoverageSnapshot(revision="c2", covered_lines={"app.py": [1, 2, 3]})
    res = CoverageSnapshot(revision="c2", covered_lines={"app.py": [2, 4, 5]})
    report = compare_coverage(cur, res)
    assert report.newly_covered_lines == {"app.py": [4, 5]}
    assert report.total_newly_covered == 2

    with pytest.raises(ValueError, match="mismatched revisions"):
        compare_coverage(cur, CoverageSnapshot(revision="c1", covered_lines={}))


def test_mutation_delta_budget_and_unique_kills() -> None:
    obs = [
        MutantObservation(
            mutant_id="m1",
            target_path="app.py",
            description="flip > to >=",
            current_suite_result="survived",
            resurrected_test_result="killed",
        ),
        MutantObservation(
            mutant_id="m2",
            target_path="app.py",
            description="change + to -",
            current_suite_result="killed",
            resurrected_test_result="killed",
        ),
    ]
    report = analyze_mutation_delta(obs, budget=10)
    assert report.uniquely_killed_mutants == ["m1"]
    assert report.evaluated_count == 2
