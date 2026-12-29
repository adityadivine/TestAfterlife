"""Deterministic multi-signal historical test genealogy engine.

Reconstructs directed TestLineage graphs and emits TestEventRecord items across
adjacent revision snapshots while preserving ambiguity and avoiding rename/move
double-counting.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from testafterlife.contracts.enums import EpistemicClass, TestEventType
from testafterlife.contracts.models import (
    LineageEdge,
    TestEventRecord,
    TestLineageRecord,
    TestVersionRecord,
    sha256_digest,
)


@dataclass
class RevisionSnapshot:
    commit_sha: str
    versions: list[TestVersionRecord]
    file_renames: dict[str, str] = field(default_factory=dict)  # old_path -> new_path


@dataclass
class GenealogyResult:
    lineages: list[TestLineageRecord]
    events: list[TestEventRecord]


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _short_name(qualified_name: str) -> str:
    return qualified_name.split("::", 1)[-1]


def _emit_event(
    *,
    repository_id: str,
    event_type: TestEventType,
    before_rev: str | None,
    after_rev: str | None,
    before_ver: TestVersionRecord | None,
    after_ver: TestVersionRecord | None,
    lineage_id: str,
    method: str,
    uncertainty: EpistemicClass = EpistemicClass.DETERMINISTIC_FINDING,
    signals: list[str] | None = None,
) -> TestEventRecord:
    raw_key = f"{repository_id}:{event_type}:{before_rev}:{after_rev}:{lineage_id}"
    return TestEventRecord(
        id=sha256_digest(raw_key)[:23],
        repository_id=repository_id,
        event_type=event_type,
        before_revision=before_rev,
        after_revision=after_rev,
        before_version_id=before_ver.id if before_ver else None,
        after_version_id=after_ver.id if after_ver else None,
        lineage_id=lineage_id,
        detection_method=method,
        uncertainty=uncertainty,
        signals=signals or [],
    )


def reconstruct_genealogy(
    repository_id: str,
    snapshots: list[RevisionSnapshot],
) -> GenealogyResult:
    """Reconstruct test lineages across ordered revision snapshots (oldest -> newest)."""
    lineages: dict[str, TestLineageRecord] = {}
    events: list[TestEventRecord] = []
    version_to_lineage: dict[str, str] = {}
    deleted_by_digest: dict[str, str] = {}  # normalized_digest -> lineage_id

    if not snapshots:
        return GenealogyResult(lineages=[], events=[])

    # Seed initial snapshot as TEST_INTRODUCED.
    first = snapshots[0]
    for ver in first.versions:
        lin_id = sha256_digest(f"lin:{repository_id}:{ver.id}")[:23]
        lin = TestLineageRecord(
            id=lin_id,
            repository_id=repository_id,
            canonical_name=ver.qualified_name,
            framework=ver.framework,
            status="disabled" if ver.is_skipped else "active",
            version_ids=[ver.id],
            introduced_commit=first.commit_sha,
            last_active_commit=first.commit_sha,
        )
        lineages[lin_id] = lin
        version_to_lineage[ver.id] = lin_id
        events.append(
            _emit_event(
                repository_id=repository_id,
                event_type=TestEventType.TEST_INTRODUCED,
                before_rev=None,
                after_rev=first.commit_sha,
                before_ver=None,
                after_ver=ver,
                lineage_id=lin_id,
                method="initial_snapshot",
                signals=["first_seen"],
            )
        )

    for prev_snap, curr_snap in zip(snapshots, snapshots[1:], strict=False):
        prev_by_qname = {v.qualified_name: v for v in prev_snap.versions}
        curr_by_qname = {v.qualified_name: v for v in curr_snap.versions}
        matched_prev: set[str] = set()
        matched_curr: set[str] = set()

        prev_sha = prev_snap.commit_sha
        curr_sha = curr_snap.commit_sha

        def _record_transition(
            old_v: TestVersionRecord,
            new_v: TestVersionRecord,
            relation: str,
            signals: list[str],
            *,
            event_type: TestEventType | None = None,
            epistemic: EpistemicClass = EpistemicClass.DETERMINISTIC_FINDING,
            ambiguous: bool = False,
            before_rev: str = prev_sha,
            after_rev: str = curr_sha,
        ) -> None:
            lin_id = version_to_lineage[old_v.id]
            lin = lineages[lin_id]
            if new_v.id not in lin.version_ids:
                lin.version_ids.append(new_v.id)
            lin.edges.append(
                LineageEdge(
                    from_version_id=old_v.id,
                    to_version_id=new_v.id,
                    relation=relation,
                    signals=signals,
                    epistemic_class=epistemic,
                    ambiguous=ambiguous,
                )
            )
            lin.last_active_commit = after_rev
            lin.canonical_name = new_v.qualified_name
            lin.framework = new_v.framework
            if ambiguous:
                lin.status = "ambiguous"
            elif new_v.is_skipped:
                lin.status = "disabled"
            else:
                lin.status = "active"
            version_to_lineage[new_v.id] = lin_id
            if event_type is not None:
                events.append(
                    _emit_event(
                        repository_id=repository_id,
                        event_type=event_type,
                        before_rev=before_rev,
                        after_rev=after_rev,
                        before_ver=old_v,
                        after_ver=new_v,
                        lineage_id=lin_id,
                        method=relation,
                        uncertainty=epistemic,
                        signals=signals,
                    )
                )

        # 1. Exact qualified name matches.
        for qname, old_v in prev_by_qname.items():
            if qname not in curr_by_qname:
                continue
            new_v = curr_by_qname[qname]
            matched_prev.add(old_v.id)
            matched_curr.add(new_v.id)
            if old_v.source_digest == new_v.source_digest and old_v.is_skipped == new_v.is_skipped:
                _record_transition(
                    old_v,
                    new_v,
                    "exact_identity",
                    ["qualified_name", "source_digest"],
                )
                continue

            if not old_v.is_skipped and new_v.is_skipped:
                _record_transition(
                    old_v,
                    new_v,
                    "disabled",
                    ["qualified_name", "skip_marker_added"],
                    event_type=TestEventType.TEST_DISABLED,
                )
            elif old_v.is_skipped and not new_v.is_skipped:
                _record_transition(
                    old_v,
                    new_v,
                    "reenabled",
                    ["qualified_name", "skip_marker_removed"],
                    event_type=TestEventType.TEST_REENABLED,
                )
            elif old_v.framework != new_v.framework:
                _record_transition(
                    old_v,
                    new_v,
                    "framework_migrated",
                    ["qualified_name", f"{old_v.framework}->{new_v.framework}"],
                    event_type=TestEventType.FRAMEWORK_MIGRATED,
                )
            else:
                old_afp = set(old_v.assertion_fingerprints)
                new_afp = set(new_v.assertion_fingerprints)
                if len(new_afp) < len(old_afp):
                    evt = TestEventType.ASSERTION_REMOVED
                elif len(new_afp) > len(old_afp):
                    evt = TestEventType.ASSERTION_ADDED
                else:
                    evt = TestEventType.TEST_MODIFIED
                _record_transition(
                    old_v,
                    new_v,
                    "modified",
                    ["qualified_name", "body_changed"],
                    event_type=evt,
                )

        rem_prev = [v for v in prev_snap.versions if v.id not in matched_prev]
        rem_curr = [v for v in curr_snap.versions if v.id not in matched_curr]

        # 2. Git file rename + identical short name -> TEST_MOVED.
        for old_v in list(rem_prev):
            renamed_path = curr_snap.file_renames.get(old_v.file_path)
            if not renamed_path:
                continue
            target_qname = f"{renamed_path}::{_short_name(old_v.qualified_name)}"
            match_new = next((v for v in rem_curr if v.qualified_name == target_qname), None)
            if match_new is not None:
                matched_prev.add(old_v.id)
                matched_curr.add(match_new.id)
                rem_prev.remove(old_v)
                rem_curr.remove(match_new)
                _record_transition(
                    old_v,
                    match_new,
                    "git_file_rename",
                    ["git_rename", "short_name"],
                    event_type=TestEventType.TEST_MOVED,
                )

        # 3. Exact normalized body digest match -> TEST_RENAMED or TEST_MOVED.
        for old_v in list(rem_prev):
            candidates = [v for v in rem_curr if v.normalized_digest == old_v.normalized_digest]
            if len(candidates) == 1:
                new_v = candidates[0]
                matched_prev.add(old_v.id)
                matched_curr.add(new_v.id)
                rem_prev.remove(old_v)
                rem_curr.remove(new_v)
                evt = (
                    TestEventType.TEST_RENAMED
                    if old_v.file_path == new_v.file_path
                    else TestEventType.TEST_MOVED
                )
                _record_transition(
                    old_v,
                    new_v,
                    "normalized_digest_match",
                    ["normalized_digest"],
                    event_type=evt,
                )
            elif len(candidates) > 1:
                # Preserve ambiguity rather than guessing one identity.
                lin_id = version_to_lineage[old_v.id]
                for cand in candidates:
                    lineages[lin_id].edges.append(
                        LineageEdge(
                            from_version_id=old_v.id,
                            to_version_id=cand.id,
                            relation="ambiguous_candidate",
                            signals=["normalized_digest_collision"],
                            epistemic_class=EpistemicClass.HEURISTIC_MATCH,
                            ambiguous=True,
                        )
                    )
                    version_to_lineage.setdefault(cand.id, lin_id)
                lineages[lin_id].status = "ambiguous"
                matched_prev.add(old_v.id)
                rem_prev.remove(old_v)

        # 4a. Many-to-one consolidation (TEST_MERGED) BEFORE 1-to-1 heuristic rename
        # so two merged tests are never split into a false rename + false deletion.
        if len(rem_prev) >= 2 and rem_curr:
            for new_v in list(rem_curr):
                new_sig = set(new_v.assertion_fingerprints) | set(new_v.referenced_symbols)
                merge_sources: list[TestVersionRecord] = []
                for old_v in rem_prev:
                    old_sig = set(old_v.assertion_fingerprints) | set(old_v.referenced_symbols)
                    if old_sig and (old_sig & new_sig):
                        merge_sources.append(old_v)
                if len(merge_sources) >= 2:
                    for old_v in merge_sources:
                        _record_transition(
                            old_v,
                            new_v,
                            "merge_candidate",
                            ["assertion_symbol_overlap"],
                            event_type=TestEventType.TEST_MERGED,
                            epistemic=EpistemicClass.HEURISTIC_MATCH,
                            ambiguous=True,
                        )
                        if old_v in rem_prev:
                            rem_prev.remove(old_v)
                            matched_prev.add(old_v.id)
                    rem_curr.remove(new_v)
                    matched_curr.add(new_v.id)

        # 4b. Bounded assertion + symbol overlap for split / heuristic candidate detection.
        for old_v in list(rem_prev):
            old_sig = set(old_v.assertion_fingerprints) | set(old_v.referenced_symbols)
            scored: list[tuple[float, TestVersionRecord]] = []
            for new_v in rem_curr:
                new_sig = set(new_v.assertion_fingerprints) | set(new_v.referenced_symbols)
                sim = _jaccard(old_sig, new_sig)
                if sim >= 0.6:
                    scored.append((sim, new_v))
            if len(scored) >= 2:
                # Split candidate (1 -> many).
                lin_id = version_to_lineage[old_v.id]
                for _, cand in scored:
                    _record_transition(
                        old_v,
                        cand,
                        "split_candidate",
                        ["assertion_symbol_overlap"],
                        event_type=TestEventType.TEST_SPLIT,
                        epistemic=EpistemicClass.HEURISTIC_MATCH,
                        ambiguous=True,
                    )
                    if cand in rem_curr:
                        rem_curr.remove(cand)
                        matched_curr.add(cand.id)
                matched_prev.add(old_v.id)
                rem_prev.remove(old_v)
            elif len(scored) == 1:
                _, cand = scored[0]
                _record_transition(
                    old_v,
                    cand,
                    "heuristic_rename_candidate",
                    ["assertion_symbol_overlap"],
                    event_type=TestEventType.TEST_RENAMED,
                    epistemic=EpistemicClass.HEURISTIC_MATCH,
                    ambiguous=True,
                )
                matched_prev.add(old_v.id)
                matched_curr.add(cand.id)
                rem_prev.remove(old_v)
                rem_curr.remove(cand)

        # 5. Remaining unmatched previous tests -> TEST_DELETED.
        for old_v in rem_prev:
            lin_id = version_to_lineage[old_v.id]
            lin = lineages[lin_id]
            lin.status = "deleted"
            lin.deleted_commit = curr_snap.commit_sha
            deleted_by_digest[old_v.normalized_digest] = lin_id
            events.append(
                _emit_event(
                    repository_id=repository_id,
                    event_type=TestEventType.TEST_DELETED,
                    before_rev=prev_snap.commit_sha,
                    after_rev=curr_snap.commit_sha,
                    before_ver=old_v,
                    after_ver=None,
                    lineage_id=lin_id,
                    method="unmatched_previous_version",
                    signals=["absent_in_after_revision"],
                )
            )

        # 6. Remaining unmatched new tests -> TEST_REINTRODUCED or TEST_INTRODUCED.
        for new_v in rem_curr:
            prior_lin_id = deleted_by_digest.pop(new_v.normalized_digest, None)
            if prior_lin_id is not None:
                lin = lineages[prior_lin_id]
                lin.status = "reintroduced"
                lin.version_ids.append(new_v.id)
                lin.last_active_commit = curr_snap.commit_sha
                version_to_lineage[new_v.id] = prior_lin_id
                events.append(
                    _emit_event(
                        repository_id=repository_id,
                        event_type=TestEventType.TEST_REINTRODUCED,
                        before_rev=lin.deleted_commit,
                        after_rev=curr_snap.commit_sha,
                        before_ver=None,
                        after_ver=new_v,
                        lineage_id=prior_lin_id,
                        method="normalized_digest_reappearance",
                        signals=["matches_previously_deleted_lineage"],
                    )
                )
            else:
                lin_id = sha256_digest(f"lin:{repository_id}:{new_v.id}")[:23]
                lineages[lin_id] = TestLineageRecord(
                    id=lin_id,
                    repository_id=repository_id,
                    canonical_name=new_v.qualified_name,
                    framework=new_v.framework,
                    status="disabled" if new_v.is_skipped else "active",
                    version_ids=[new_v.id],
                    introduced_commit=curr_snap.commit_sha,
                    last_active_commit=curr_snap.commit_sha,
                )
                version_to_lineage[new_v.id] = lin_id
                events.append(
                    _emit_event(
                        repository_id=repository_id,
                        event_type=TestEventType.TEST_INTRODUCED,
                        before_rev=prev_snap.commit_sha,
                        after_rev=curr_snap.commit_sha,
                        before_ver=None,
                        after_ver=new_v,
                        lineage_id=lin_id,
                        method="new_unmatched_version",
                        signals=["first_seen"],
                    )
                )

    return GenealogyResult(lineages=list(lineages.values()), events=events)
