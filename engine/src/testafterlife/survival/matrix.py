"""Behavioural survival matrix and non-monotonic transition localization."""

from __future__ import annotations

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import ExecutionStatus
from testafterlife.contracts.models import SurvivalObservation, sha256_digest


class SurvivalRow(BaseModel):
    lineage_id: str
    cells: dict[str, SurvivalObservation]


class SurvivalMatrix(BaseModel):
    revisions: list[str]
    rows: list[SurvivalRow] = Field(default_factory=list)


class TransitionFinding(BaseModel):
    lineage_id: str
    from_revision: str
    to_revision: str
    from_status: ExecutionStatus
    to_status: ExecutionStatus
    classification: str  # "EXACT_ADJACENT_TRANSITION" | "CANDIDATE_INTERVAL" | "INCONCLUSIVE"
    is_non_monotonic: bool = False


def build_survival_matrix(
    lineage_ids: list[str],
    revisions: list[str],
    observations: list[SurvivalObservation],
) -> SurvivalMatrix:
    """Build a survival matrix without interpolating untested revisions.

    When conflicting observations exist for the same (lineage_id, revision), the cell
    is surfaced as FLAKY rather than silently overwriting one observation with another.
    """
    obs_map: dict[tuple[str, str], SurvivalObservation] = {}
    for obs in observations:
        key = (obs.lineage_id, obs.revision)
        existing = obs_map.get(key)
        if existing is None:
            obs_map[key] = obs
        elif existing.status != obs.status:
            obs_map[key] = SurvivalObservation(
                id=sha256_digest(f"conflict:{obs.lineage_id}:{obs.revision}")[:23],
                lineage_id=obs.lineage_id,
                revision=obs.revision,
                status=ExecutionStatus.FLAKY,
                experiment_id=obs.experiment_id or existing.experiment_id,
                observed_at=obs.observed_at or existing.observed_at,
                is_interpolated=False,
            )
    rows: list[SurvivalRow] = []
    for lin_id in lineage_ids:
        cells: dict[str, SurvivalObservation] = {}
        for rev in revisions:
            if (lin_id, rev) in obs_map:
                cells[rev] = obs_map[(lin_id, rev)]
            else:
                cells[rev] = SurvivalObservation(
                    id=sha256_digest(f"untested:{lin_id}:{rev}")[:23],
                    lineage_id=lin_id,
                    revision=rev,
                    status=ExecutionStatus.NOT_EXECUTED,
                    is_interpolated=False,
                )
        rows.append(SurvivalRow(lineage_id=lin_id, cells=cells))
    return SurvivalMatrix(revisions=list(revisions), rows=rows)


def localize_transitions(
    lineage_id: str,
    ordered_revisions: list[str],
    cells: dict[str, SurvivalObservation],
) -> list[TransitionFinding]:
    """Detect all PASS<->FAIL transitions across ordered revisions without assuming monotonicity."""
    tested: list[tuple[int, str, ExecutionStatus]] = []
    for idx, rev in enumerate(ordered_revisions):
        obs = cells.get(rev)
        if obs is None:
            continue
        if obs.status in {ExecutionStatus.PASS, ExecutionStatus.ASSERTION_FAILURE}:
            tested.append((idx, rev, obs.status))

    raw: list[tuple[int, str, ExecutionStatus, int, str, ExecutionStatus]] = []
    for (i1, r1, s1), (i2, r2, s2) in zip(tested, tested[1:], strict=False):
        if s1 != s2:
            raw.append((i1, r1, s1, i2, r2, s2))

    non_mono = len(raw) > 1
    findings: list[TransitionFinding] = []
    for i1, r1, s1, i2, r2, s2 in raw:
        cls = "EXACT_ADJACENT_TRANSITION" if (i2 - i1) == 1 else "CANDIDATE_INTERVAL"
        findings.append(
            TransitionFinding(
                lineage_id=lineage_id,
                from_revision=r1,
                to_revision=r2,
                from_status=s1,
                to_status=s2,
                classification=cls,
                is_non_monotonic=non_mono,
            )
        )
    return findings
