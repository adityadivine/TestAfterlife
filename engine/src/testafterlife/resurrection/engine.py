"""Test transplantation, mechanical adaptation, and resurrection experiment planning."""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import ExecutionStatus, TransplantationMode
from testafterlife.contracts.models import ExperimentPlan, sha256_digest
from testafterlife.transplantation.reconstruct import ReconstructionArtifact


class AdaptationRecord(BaseModel):
    kind: str  # "import_path" | "symbol_rename" | "assisted_diff"
    file_path: str
    before: str
    after: str
    approved: bool = False


class TransplantationPlan(BaseModel):
    id: str
    repository_id: str
    artifact_id: str
    source_revision: str
    target_revision: str
    mode: TransplantationMode
    original_test_source: str
    adapted_test_source: str
    adaptations: list[AdaptationRecord] = Field(default_factory=list)
    adaptation_digest: str = ""
    assertions_modified: bool = False

    def seal(self) -> TransplantationPlan:
        self.adaptation_digest = sha256_digest(
            f"{self.mode}:{self.artifact_id}:{self.target_revision}:{self.adapted_test_source}"
        )
        return self


def create_transplantation_plan(
    artifact: ReconstructionArtifact,
    *,
    target_revision: str,
    mode: TransplantationMode = TransplantationMode.EXACT,
    import_rewrites: dict[str, str] | None = None,
    assisted_source: str | None = None,
    assisted_approved: bool = False,
) -> TransplantationPlan:
    """Create a transplantation plan preserving original historical test source."""
    test_file = next((f for f in artifact.files if f.role == "test"), None)
    if test_file is None:
        raise ValueError("ReconstructionArtifact is missing its primary test file.")

    original_src = test_file.content
    adapted_src = original_src
    adaptations: list[AdaptationRecord] = []

    if mode == TransplantationMode.MECHANICAL and import_rewrites:
        for old_mod, new_mod in import_rewrites.items():
            pattern = re.compile(rf"\b(from\s+){re.escape(old_mod)}(\s+import\b)")
            updated, count = pattern.subn(rf"\1{new_mod}\2", adapted_src)
            if count > 0:
                adapted_src = updated
                adaptations.append(
                    AdaptationRecord(
                        kind="import_path",
                        file_path=test_file.path,
                        before=f"from {old_mod} import",
                        after=f"from {new_mod} import",
                        approved=True,
                    )
                )
    elif mode == TransplantationMode.ASSISTED:
        if assisted_source is None:
            raise ValueError("ASSISTED mode requires explicit assisted_source.")
        if not assisted_approved:
            raise ValueError("ASSISTED mode requires explicit user approval of the diff.")
        adapted_src = assisted_source
        adaptations.append(
            AdaptationRecord(
                kind="assisted_diff",
                file_path=test_file.path,
                before=original_src,
                after=assisted_source,
                approved=True,
            )
        )

    # Detect whether assert lines changed compared to original (recorded explicitly).
    orig_asserts = [line.strip() for line in original_src.splitlines() if "assert " in line]
    new_asserts = [line.strip() for line in adapted_src.splitlines() if "assert " in line]

    return TransplantationPlan(
        id=sha256_digest(f"tp:{artifact.id}:{target_revision}:{mode}")[:23],
        repository_id=artifact.repository_id,
        artifact_id=artifact.id,
        source_revision=artifact.source_revision,
        target_revision=target_revision,
        mode=mode,
        original_test_source=original_src,
        adapted_test_source=adapted_src,
        adaptations=adaptations,
        assertions_modified=(orig_asserts != new_asserts),
    ).seal()


def build_resurrection_experiment_plan(
    tplan: TransplantationPlan,
    *,
    test_version_id: str,
    command: list[str],
    container_image: str,
    timeout_seconds: int = 120,
) -> ExperimentPlan:
    """Build a sealed immutable ExperimentPlan from a TransplantationPlan."""
    return ExperimentPlan(
        id=sha256_digest(f"exp:{tplan.id}:{tplan.adaptation_digest}")[:23],
        repository_id=tplan.repository_id,
        test_version_id=test_version_id,
        source_revision=tplan.source_revision,
        target_revision=tplan.target_revision,
        mode=tplan.mode,
        adaptation_digest=tplan.adaptation_digest,
        command=command,
        container_image=container_image,
        network_policy="none",
        timeout_seconds=timeout_seconds,
    ).seal()


def classify_baseline_outcome(status: ExecutionStatus | None) -> str:
    """Map an execution result on the original source revision to a baseline outcome."""
    if status is None or status == ExecutionStatus.NOT_EXECUTED:
        return "HISTORICAL_NOT_EXECUTED"
    if status == ExecutionStatus.PASS:
        return "HISTORICAL_PASS"
    if status == ExecutionStatus.ASSERTION_FAILURE:
        return "HISTORICAL_ASSERTION_FAILURE"
    if status in {ExecutionStatus.COLLECTION_FAILURE, ExecutionStatus.IMPORT_FAILURE}:
        return "HISTORICAL_COLLECTION_FAILURE"
    if status == ExecutionStatus.FLAKY:
        return "HISTORICAL_FLAKY"
    return "HISTORICAL_INFRASTRUCTURE_FAILURE"
