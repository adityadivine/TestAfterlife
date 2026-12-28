"""Transparent rule-based restoration recommendation engine."""

from __future__ import annotations

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import (
    CompatibilityStatus,
    EpistemicClass,
    ExecutionStatus,
    RecommendationClass,
    ReplacementClass,
)


class RecommendationInput(BaseModel):
    lineage_id: str
    test_name: str
    baseline_verified: bool = False
    target_compatibility: CompatibilityStatus = CompatibilityStatus.UNKNOWN
    replacement_class: ReplacementClass = ReplacementClass.NO_CANDIDATE_FOUND
    deletion_category: str = "UNKNOWN_REASON"
    target_execution: ExecutionStatus = ExecutionStatus.NOT_EXECUTED
    adds_coverage: bool = False
    kills_unique_mutant: bool = False
    is_flaky: bool = False


class RestorationRecommendation(BaseModel):
    lineage_id: str
    test_name: str
    classification: RecommendationClass
    positive_signals: list[str] = Field(default_factory=list)
    negative_signals: list[str] = Field(default_factory=list)
    epistemic_class: EpistemicClass = EpistemicClass.DETERMINISTIC_FINDING
    note: str = "Rule-based recommendation derived from inspectable signals; not a bug probability."


def recommend_restoration(inp: RecommendationInput) -> RestorationRecommendation:
    """Classify a deleted historical test using transparent positive and negative signals."""
    pos: list[str] = []
    neg: list[str] = []

    if inp.baseline_verified:
        pos.append("historical_baseline_verified")
    if inp.target_compatibility == CompatibilityStatus.COMPATIBLE:
        pos.append("compatible_with_target")
    if inp.replacement_class == ReplacementClass.NO_CANDIDATE_FOUND:
        pos.append("no_replacement_candidate_found")
    if inp.adds_coverage:
        pos.append("adds_measured_coverage")
    if inp.kills_unique_mutant:
        pos.append("kills_unique_mutant")
    if inp.target_execution == ExecutionStatus.ASSERTION_FAILURE:
        pos.append("observed_behavioural_mismatch")

    if inp.deletion_category == "FEATURE_REMOVED":
        neg.append("documented_feature_removed")
    if inp.replacement_class in {
        ReplacementClass.DOCUMENTED_REPLACEMENT,
        ReplacementClass.EXACT_STRUCTURAL_MATCH,
    }:
        neg.append("strong_or_documented_replacement")
    if inp.is_flaky:
        neg.append("historically_flaky")
    if inp.target_compatibility in {
        CompatibilityStatus.MISSING_DEPENDENCIES,
        CompatibilityStatus.TARGET_API_REMOVED,
        CompatibilityStatus.REQUIRES_MANUAL_ADAPTATION,
        CompatibilityStatus.SOURCE_INCOMPLETE,
    }:
        neg.append(f"compatibility={inp.target_compatibility.value}")

    if inp.deletion_category == "FEATURE_REMOVED":
        cls = RecommendationClass.LIKELY_OBSOLETE_WITH_EVIDENCE
    elif inp.replacement_class in {
        ReplacementClass.DOCUMENTED_REPLACEMENT,
        ReplacementClass.EXACT_STRUCTURAL_MATCH,
    }:
        cls = RecommendationClass.POSSIBLE_REDUNDANCY
    elif inp.target_execution == ExecutionStatus.ASSERTION_FAILURE and inp.baseline_verified:
        cls = RecommendationClass.INVESTIGATE_BEHAVIOURAL_CHANGE
    elif inp.target_compatibility in {
        CompatibilityStatus.REQUIRES_MANUAL_ADAPTATION,
        CompatibilityStatus.COMPATIBLE_WITH_MECHANICAL_ADAPTATION,
    }:
        cls = RecommendationClass.REQUIRES_ADAPTATION
    elif inp.baseline_verified and (inp.adds_coverage or inp.kills_unique_mutant):
        cls = RecommendationClass.RESTORATION_CANDIDATE
    else:
        cls = RecommendationClass.INSUFFICIENT_EVIDENCE

    return RestorationRecommendation(
        lineage_id=inp.lineage_id,
        test_name=inp.test_name,
        classification=cls,
        positive_signals=pos,
        negative_signals=neg,
    )
