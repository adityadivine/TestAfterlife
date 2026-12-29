"""Bounded typed-state investigation workflow with SQLite checkpoints and approval pauses."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from testafterlife.ai.chains.grounded_qa import (
    GroundedClaim,
    GroundedResponse,
    build_grounded_response,
)
from testafterlife.ai.retrieval.hybrid_index import HybridEvidenceIndex, RetrievalHit

WorkflowStatus = Literal["RUNNING", "PAUSED_FOR_APPROVAL", "COMPLETED", "BUDGET_EXHAUSTED"]
QueryMode = Literal["RETROSPECTIVE_INVESTIGATION", "HISTORICAL_KNOWLEDGE_RECONSTRUCTION"]


class InvestigationState(BaseModel):
    investigation_id: str
    repository_id: str
    question: str
    query_mode: QueryMode = "RETROSPECTIVE_INVESTIGATION"
    historical_cutoff: str | None = None
    step_count: int = 0
    max_steps: int = 6
    status: WorkflowStatus = "RUNNING"
    current_node: str = "classify"
    activity_log: list[str] = Field(default_factory=list)
    retrieved_hits: list[RetrievalHit] = Field(default_factory=list)
    requires_experiment: bool = False
    proposed_experiment_note: str | None = None
    human_approved: bool = False
    final_response: GroundedResponse | None = None


class WorkflowCheckpointStore:
    """Persist InvestigationState snapshots in SQLite so workflows survive restarts."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS workflow_checkpoints (
                    investigation_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    current_node TEXT NOT NULL,
                    state_json TEXT NOT NULL
                );
                """
            )

    def save(self, state: InvestigationState) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO workflow_checkpoints "
                "(investigation_id, status, current_node, state_json) VALUES (?, ?, ?, ?);",
                (state.investigation_id, state.status, state.current_node, state.model_dump_json()),
            )

    def load(self, investigation_id: str) -> InvestigationState | None:
        row = self._conn.execute(
            "SELECT state_json FROM workflow_checkpoints WHERE investigation_id = ?;",
            (investigation_id,),
        ).fetchone()
        return InvestigationState.model_validate_json(row[0]) if row else None

    def close(self) -> None:
        self._conn.close()


def run_investigation_workflow(
    state: InvestigationState,
    index: HybridEvidenceIndex,
    checkpoints: WorkflowCheckpointStore,
) -> InvestigationState:
    """Execute bounded workflow nodes until completion, approval pause, or step budget."""
    while state.status == "RUNNING":
        if state.step_count >= state.max_steps:
            state.status = "BUDGET_EXHAUSTED"
            state.activity_log.append("budget_exhausted")
            checkpoints.save(state)
            break

        state.step_count += 1
        node = state.current_node

        if node == "classify":
            q_lower = state.question.lower()
            state.requires_experiment = any(
                kw in q_lower for kw in ("execute", "resurrect", "run test", "reproduce")
            )
            state.activity_log.append(f"classify(requires_experiment={state.requires_experiment})")
            state.current_node = "retrieve"

        elif node == "retrieve":
            exclude_modern = (
                state.query_mode == "HISTORICAL_KNOWLEDGE_RECONSTRUCTION"
                or bool(state.historical_cutoff)
            )
            hits = index.search(
                state.question,
                repository_id=state.repository_id,
                historical_cutoff=state.historical_cutoff,
                exclude_present_day_experiments=exclude_modern,
                top_k=5,
            )
            state.retrieved_hits = hits
            state.activity_log.append(f"retrieve(hits={len(hits)})")
            state.current_node = "evaluate_sufficiency"

        elif node == "evaluate_sufficiency":
            if state.requires_experiment and not state.human_approved:
                state.proposed_experiment_note = (
                    "Execution requested: generate immutable ExperimentPlan and await "
                    "explicit human SHA-256 digest approval (AI cannot self-approve)."
                )
                state.status = "PAUSED_FOR_APPROVAL"
                state.activity_log.append("pause_for_human_approval")
            else:
                state.activity_log.append("sufficiency_ok")
                state.current_node = "synthesize"

        elif node == "synthesize":
            claims = [
                GroundedClaim(
                    statement=f"Retrieved evidence from {h.chunk.source_path}",
                    evidence_ids=[h.chunk.evidence_id],
                )
                for h in state.retrieved_hits[:3]
            ]
            answer = (
                f"Found {len(state.retrieved_hits)} eligible evidence chunk(s) "
                "within the requested repository and historical scope."
                if state.retrieved_hits
                else "Insufficient evidence found within scope."
            )
            state.final_response = build_grounded_response(
                state.question,
                answer,
                claims,
                state.retrieved_hits,
                historical_cutoff=state.historical_cutoff,
            )
            state.status = "COMPLETED"
            state.current_node = "end"
            state.activity_log.append("completed")

        checkpoints.save(state)

    return state
