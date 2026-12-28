"""Bounded mutation-based test value comparison."""

from __future__ import annotations

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import EpistemicClass


class MutantObservation(BaseModel):
    mutant_id: str
    target_path: str
    description: str
    current_suite_result: str  # "killed" | "survived" | "timeout" | "error" | "equivalent_unknown"
    resurrected_test_result: str


class MutationDeltaReport(BaseModel):
    budget: int
    evaluated_count: int
    uniquely_killed_mutants: list[str] = Field(default_factory=list)
    epistemic_class: EpistemicClass = EpistemicClass.EXPERIMENTAL_FINDING
    note: str = (
        "Killing a mutant surviving the current suite is scoped evidence of extra sensitivity, "
        "not proof that the mutant represents a real production defect."
    )


def analyze_mutation_delta(
    observations: list[MutantObservation],
    *,
    budget: int = 50,
) -> MutationDeltaReport:
    """Summarize mutants killed by a resurrected test that survived the current suite."""
    bounded = observations[:budget]
    unique_kills = [
        obs.mutant_id
        for obs in bounded
        if obs.current_suite_result == "survived" and obs.resurrected_test_result == "killed"
    ]
    return MutationDeltaReport(
        budget=budget,
        evaluated_count=len(bounded),
        uniquely_killed_mutants=unique_kills,
    )
