"""Unit tests for bounded investigation workflows, checkpoints, and approval pauses."""

from __future__ import annotations

from pathlib import Path

from testafterlife.ai.agents.workflow import (
    InvestigationState,
    WorkflowCheckpointStore,
    run_investigation_workflow,
)
from testafterlife.ai.retrieval.hybrid_index import HybridEvidenceIndex


def test_workflow_completes_and_persists_checkpoint(tmp_path: Path) -> None:
    index = HybridEvidenceIndex(tmp_path / "idx.sqlite")
    index.index_document(
        evidence_id="ev-1",
        repository_id="r1",
        evidence_type="commit",
        source_path="tests/test_auth.py",
        text="deleted test_session_expiration in commit d4b92e0",
        source_timestamp="2023-01-01T00:00:00Z",
    )
    cp = WorkflowCheckpointStore(tmp_path / "cp.sqlite")
    state = InvestigationState(
        investigation_id="wf-1",
        repository_id="r1",
        question="Why was test_session_expiration deleted?",
    )
    done = run_investigation_workflow(state, index, cp)
    assert done.status == "COMPLETED"
    assert done.final_response is not None
    assert done.final_response.insufficient_evidence is False

    reloaded = cp.load("wf-1")
    assert reloaded is not None
    assert reloaded.status == "COMPLETED"
    cp.close()
    index.close()


def test_workflow_pauses_for_human_approval_before_execution(tmp_path: Path) -> None:
    index = HybridEvidenceIndex(tmp_path / "idx2.sqlite")
    cp = WorkflowCheckpointStore(tmp_path / "cp2.sqlite")
    state = InvestigationState(
        investigation_id="wf-exec",
        repository_id="r1",
        question="Please resurrect and execute the deleted session test",
    )
    paused = run_investigation_workflow(state, index, cp)
    assert paused.status == "PAUSED_FOR_APPROVAL"
    assert paused.proposed_experiment_note is not None
    assert "AI cannot self-approve" in paused.proposed_experiment_note
    cp.close()
    index.close()


def test_historical_knowledge_reconstruction_excludes_modern_experiments(tmp_path: Path) -> None:
    index = HybridEvidenceIndex(tmp_path / "idx3.sqlite")
    index.index_document(
        evidence_id="ev-modern",
        repository_id="r1",
        evidence_type="experiment_result",
        source_path="exp/modern.json",
        text="deleted test failed in 2026 container run",
        source_timestamp="2026-01-01T00:00:00Z",
    )
    cp = WorkflowCheckpointStore(tmp_path / "cp3.sqlite")
    state = InvestigationState(
        investigation_id="wf-hist",
        repository_id="r1",
        question="What was knowable about the deleted test?",
        query_mode="HISTORICAL_KNOWLEDGE_RECONSTRUCTION",
    )
    done = run_investigation_workflow(state, index, cp)
    assert done.status == "COMPLETED"
    assert done.retrieved_hits == []
    assert done.final_response is not None
    assert done.final_response.insufficient_evidence is True
    cp.close()
    index.close()
