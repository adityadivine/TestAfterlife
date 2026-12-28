"""Canonical Pydantic v2 models and deterministic hashing helpers."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import (
    AssertionStrengthClass,
    EpistemicClass,
    ExecutionStatus,
    Framework,
    HistoryScope,
    RecommendationClass,
    TestEventType,
    TransplantationMode,
)

SCHEMA_VERSION = "v1"


def canonical_json(data: Any) -> str:
    """Serialize data deterministically for hashing."""
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_digest(value: str | bytes) -> str:
    """Compute a prefixed SHA-256 hex digest."""
    raw = value.encode("utf-8") if isinstance(value, str) else value
    return f"sha256:{hashlib.sha256(raw).hexdigest()}"


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


class SourceRange(BaseModel):
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    start_col: int | None = Field(default=None, ge=0)
    end_col: int | None = Field(default=None, ge=0)


class RepositoryRecord(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    name: str
    source_type: str  # "local" | "github" | "remote" | "synthetic"
    location: str
    default_branch: str = "main"
    history_scope: HistoryScope = HistoryScope.FIRST_PARENT
    created_at: str = Field(default_factory=utc_now_iso)
    is_synthetic: bool = False


class AssertionRecord(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    test_version_id: str
    kind: str
    operator: str | None = None
    expression: str
    expected_repr: str | None = None
    fingerprint: str
    source_range: SourceRange | None = None
    strength_classification: AssertionStrengthClass = AssertionStrengthClass.UNKNOWN
    language: str = "python"


class TestVersionRecord(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    repository_id: str
    commit_sha: str
    commit_timestamp: str | None = None
    file_path: str
    framework: Framework = Framework.UNKNOWN
    qualified_name: str
    source_range: SourceRange
    source_digest: str
    normalized_digest: str
    assertion_fingerprints: list[str] = Field(default_factory=list)
    assertions: list[AssertionRecord] = Field(default_factory=list)
    fixtures: list[str] = Field(default_factory=list)
    referenced_symbols: list[str] = Field(default_factory=list)
    parameterized: bool = False
    parameter_count: int | None = None
    is_skipped: bool = False
    skip_reason: str | None = None
    is_xfail: bool = False
    dynamic_unresolved: bool = False
    snapshot_refs: list[str] = Field(default_factory=list)
    source_snippet: str | None = None
    provenance: str = "git_ast"


class TestEventRecord(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    repository_id: str
    event_type: TestEventType
    before_revision: str | None = None
    after_revision: str | None = None
    before_version_id: str | None = None
    after_version_id: str | None = None
    lineage_id: str | None = None
    detection_method: str
    uncertainty: EpistemicClass = EpistemicClass.DETERMINISTIC_FINDING
    signals: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    details: dict[str, Any] = Field(default_factory=dict)


class LineageEdge(BaseModel):
    from_version_id: str
    to_version_id: str
    relation: str
    signals: list[str] = Field(default_factory=list)
    epistemic_class: EpistemicClass = EpistemicClass.DETERMINISTIC_FINDING
    ambiguous: bool = False


class TestLineageRecord(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    repository_id: str
    canonical_name: str
    framework: Framework = Framework.UNKNOWN
    status: str  # "active" | "deleted" | "disabled" | "ambiguous" | "reintroduced"
    version_ids: list[str] = Field(default_factory=list)
    edges: list[LineageEdge] = Field(default_factory=list)
    introduced_commit: str | None = None
    last_active_commit: str | None = None
    deleted_commit: str | None = None
    epistemic_class: EpistemicClass = EpistemicClass.DETERMINISTIC_FINDING


class EvidenceItem(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    evidence_type: str
    source: str
    revision: str | None = None
    source_timestamp: str | None = None
    observation_timestamp: str = Field(default_factory=utc_now_iso)
    content_digest: str
    epistemic_class: EpistemicClass
    related_test_ids: list[str] = Field(default_factory=list)
    related_experiment_ids: list[str] = Field(default_factory=list)
    summary: str
    storage_ref: str | None = None
    redacted: bool = False


class ExperimentPlan(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    repository_id: str
    test_version_id: str
    source_revision: str
    target_revision: str
    mode: TransplantationMode = TransplantationMode.EXACT
    adaptation_digest: str = ""
    command: list[str]
    container_image: str
    network_policy: str = "none"
    cpu_limit: str = "1.0"
    memory_limit: str = "512m"
    pids_limit: int = 128
    timeout_seconds: int = 120
    env_allowlist: list[str] = Field(default_factory=list)
    mounts: list[str] = Field(default_factory=list)
    plan_digest: str = ""

    def compute_digest(self) -> str:
        payload = self.model_dump(exclude={"plan_digest"})
        return sha256_digest(canonical_json(payload))

    def seal(self) -> ExperimentPlan:
        self.plan_digest = self.compute_digest()
        return self


class ExperimentApproval(BaseModel):
    schema_version: str = SCHEMA_VERSION
    plan_id: str
    plan_digest: str
    approved_by: str
    approved_at: str = Field(default_factory=utc_now_iso)
    scope_note: str = ""


class ExperimentResult(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    plan_id: str
    plan_digest: str
    status: ExecutionStatus
    exit_code: int | None = None
    duration_ms: int | None = None
    stdout_excerpt: str = ""
    stderr_excerpt: str = ""
    executed_at: str = Field(default_factory=utc_now_iso)
    isolation_backend: str = "none"
    raw_log_ref: str | None = None


class SurvivalObservation(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    lineage_id: str
    revision: str
    status: ExecutionStatus
    experiment_id: str | None = None
    observed_at: str | None = None
    is_interpolated: bool = False


class FindingRecord(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    repository_id: str
    category: str
    title: str
    summary: str
    epistemic_class: EpistemicClass
    lineage_id: str | None = None
    recommendation: RecommendationClass | None = None
    signals: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)


class InvestigationBundle(BaseModel):
    schema_version: str = SCHEMA_VERSION
    id: str
    title: str
    is_synthetic: bool = False
    repository: RepositoryRecord
    test_versions: list[TestVersionRecord] = Field(default_factory=list)
    lineages: list[TestLineageRecord] = Field(default_factory=list)
    events: list[TestEventRecord] = Field(default_factory=list)
    findings: list[FindingRecord] = Field(default_factory=list)
    survival_observations: list[SurvivalObservation] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)
    created_at: str = Field(default_factory=utc_now_iso)
