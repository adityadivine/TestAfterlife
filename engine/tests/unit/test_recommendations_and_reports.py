"""Unit tests for restoration recommendations and safe CSV/HTML/patch exporters."""

from testafterlife.contracts.enums import (
    CompatibilityStatus,
    ExecutionStatus,
    RecommendationClass,
    ReplacementClass,
)
from testafterlife.recommendations.engine import RecommendationInput, recommend_restoration
from testafterlife.reports.exporters import (
    export_recommendations_csv,
    export_recommendations_html,
    export_restoration_patch,
)


def test_recommendation_classifications() -> None:
    obsolete = recommend_restoration(
        RecommendationInput(
            lineage_id="l1",
            test_name="test_old_feature",
            deletion_category="FEATURE_REMOVED",
        )
    )
    assert obsolete.classification == RecommendationClass.LIKELY_OBSOLETE_WITH_EVIDENCE

    mismatch = recommend_restoration(
        RecommendationInput(
            lineage_id="l2",
            test_name="test_session_exp",
            baseline_verified=True,
            target_compatibility=CompatibilityStatus.COMPATIBLE,
            target_execution=ExecutionStatus.ASSERTION_FAILURE,
        )
    )
    assert mismatch.classification == RecommendationClass.INVESTIGATE_BEHAVIOURAL_CHANGE

    restore = recommend_restoration(
        RecommendationInput(
            lineage_id="l3",
            test_name="test_rounding",
            baseline_verified=True,
            target_compatibility=CompatibilityStatus.COMPATIBLE,
            replacement_class=ReplacementClass.NO_CANDIDATE_FOUND,
            kills_unique_mutant=True,
        )
    )
    assert restore.classification == RecommendationClass.RESTORATION_CANDIDATE


def test_safe_exporters_neutralize_xss_and_csv_formulas() -> None:
    rec = recommend_restoration(
        RecommendationInput(
            lineage_id="l-evil",
            test_name='=cmd|"/c calc"!A0 <script>alert(1)</script>',
            baseline_verified=True,
            adds_coverage=True,
        )
    )
    csv_out = export_recommendations_csv([rec])
    assert "'=cmd|" in csv_out

    html_out = export_recommendations_html("Report <img src=x onerror=alert(1)>", [rec])
    assert "<script>" not in html_out
    assert "&lt;script&gt;" in html_out
    assert "default-src 'none'" in html_out

    patch = export_restoration_patch(
        file_path="tests/test_restored.py",
        source_revision="abc111",
        target_revision="def222",
        test_source="def test_x():\n    assert 1 == 1\n",
    )
    assert "DO NOT AUTO-APPLY" in patch
    assert "Source revision: abc111" in patch
    assert "+def test_x():" in patch
