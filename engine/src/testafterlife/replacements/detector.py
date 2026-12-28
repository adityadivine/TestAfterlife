"""Multi-signal replacement candidate detection for deleted tests.

Scores are transparent heuristic ranking signals, never calibrated probabilities
or proof of semantic equivalence.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import EpistemicClass, ReplacementClass
from testafterlife.contracts.models import TestVersionRecord


class ReplacementCandidate(BaseModel):
    deleted_version_id: str
    candidate_version_id: str
    candidate_name: str
    candidate_path: str
    classification: ReplacementClass
    epistemic_class: EpistemicClass
    ranking_signal: float
    signals: list[str] = Field(default_factory=list)
    note: str = (
        "Heuristic candidate only; structural/symbol overlap does not prove semantic equivalence."
    )


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def find_replacement_candidates(
    deleted: TestVersionRecord,
    pool: list[TestVersionRecord],
    *,
    documented_replacement_names: set[str] | None = None,
    max_candidates: int = 5,
) -> list[ReplacementCandidate]:
    """Rank candidate replacement tests for a deleted historical test version."""
    doc_names = documented_replacement_names or set()
    del_assertions = set(deleted.assertion_fingerprints)
    del_symbols = set(deleted.referenced_symbols)
    del_fixtures = set(deleted.fixtures)

    candidates: list[ReplacementCandidate] = []
    for cand in pool:
        if cand.id == deleted.id:
            continue
        signals: list[str] = []
        if cand.qualified_name in doc_names or cand.qualified_name.split("::")[-1] in doc_names:
            candidates.append(
                ReplacementCandidate(
                    deleted_version_id=deleted.id,
                    candidate_version_id=cand.id,
                    candidate_name=cand.qualified_name,
                    candidate_path=cand.file_path,
                    classification=ReplacementClass.DOCUMENTED_REPLACEMENT,
                    epistemic_class=EpistemicClass.DOCUMENTED,
                    ranking_signal=1.0,
                    signals=["documented_in_commit_context"],
                    note="Explicitly named as replacement in documentary evidence.",
                )
            )
            continue

        if cand.normalized_digest == deleted.normalized_digest:
            candidates.append(
                ReplacementCandidate(
                    deleted_version_id=deleted.id,
                    candidate_version_id=cand.id,
                    candidate_name=cand.qualified_name,
                    candidate_path=cand.file_path,
                    classification=ReplacementClass.EXACT_STRUCTURAL_MATCH,
                    epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
                    ranking_signal=0.95,
                    signals=["normalized_digest_equal"],
                    note="Normalized syntax tree matches identically.",
                )
            )
            continue

        a_sim = _jaccard(del_assertions, set(cand.assertion_fingerprints))
        s_sim = _jaccard(del_symbols, set(cand.referenced_symbols))
        f_sim = _jaccard(del_fixtures, set(cand.fixtures))

        if a_sim > 0:
            signals.append(f"assertion_overlap={a_sim:.2f}")
        if s_sim > 0:
            signals.append(f"symbol_overlap={s_sim:.2f}")
        if f_sim > 0:
            signals.append(f"fixture_overlap={f_sim:.2f}")

        if not signals:
            continue

        # Bounded deterministic weighting (ranking signal only).
        score = round(0.55 * a_sim + 0.35 * s_sim + 0.10 * f_sim, 4)
        if score >= 0.6:
            cls = ReplacementClass.STRONG_REPLACEMENT_CANDIDATE
        elif score >= 0.25:
            cls = ReplacementClass.PARTIAL_REPLACEMENT_CANDIDATE
        else:
            continue

        candidates.append(
            ReplacementCandidate(
                deleted_version_id=deleted.id,
                candidate_version_id=cand.id,
                candidate_name=cand.qualified_name,
                candidate_path=cand.file_path,
                classification=cls,
                epistemic_class=EpistemicClass.HEURISTIC_MATCH,
                ranking_signal=score,
                signals=signals,
            )
        )

    candidates.sort(key=lambda c: c.ranking_signal, reverse=True)
    return candidates[:max_candidates]
