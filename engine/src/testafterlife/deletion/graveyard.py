"""Test graveyard, deletion context investigation, disablement observatory, and snapshots."""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import EpistemicClass, Framework, TestEventType
from testafterlife.contracts.models import TestEventRecord, TestLineageRecord, TestVersionRecord
from testafterlife.history.models import CommitRecord

_DOCUMENTED_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "FEATURE_REMOVED",
        re.compile(r"\b(remov(?:e|ed|ing)\s+feature|drop\s+legacy|deprecat)", re.I),
    ),
    (
        "BEHAVIOUR_INTENTIONALLY_CHANGED",
        re.compile(
            r"\b(breaking|intent(?:ional)?\s+change|behavior\s+change|behaviour\s+change)", re.I
        ),
    ),
    (
        "TEST_REPLACED",
        re.compile(r"\breplac(?:e|ed|es|ing)\s+(?:with|by)\b|\bsuperseded\s+by\b", re.I),
    ),
    ("TEST_CONSOLIDATED", re.compile(r"\bconsolidat(?:e|ed|ing)\b|\bmerge(?:d)?\s+tests?\b", re.I)),
    (
        "FRAMEWORK_MIGRATED",
        re.compile(r"\bmigrat(?:e|ed|ing)\s+to\s+(?:vitest|jest|pytest|node:test)", re.I),
    ),
    ("TEST_FLAKY", re.compile(r"\bflak(?:y|iness)\b|\bintermittent\b", re.I)),
    ("TEST_OBSOLETE", re.compile(r"\bobsolete\b|\bno\s+longer\s+needed\b", re.I)),
    ("TEST_REDUNDANT", re.compile(r"\bredundant\b|\bduplicate\b", re.I)),
    ("TEST_DISABLED", re.compile(r"\bdisable(?:d|s)?\b|\bskip(?:ped)?\b", re.I)),
]


class GraveyardEntry(BaseModel):
    lineage_id: str
    original_name: str
    last_known_path: str
    framework: Framework
    deletion_status: str  # "confirmed_deletion" | "ambiguous" | "disabled"
    introduced_commit: str | None = None
    last_active_commit: str | None = None
    deletion_commit: str | None = None
    historical_assertions: list[str] = Field(default_factory=list)
    referenced_symbols: list[str] = Field(default_factory=list)
    deletion_category: str = "UNKNOWN_REASON"
    deletion_evidence_class: EpistemicClass = EpistemicClass.UNKNOWN
    commit_subject: str | None = None
    is_generic_message: bool = False


class DisablementEntry(BaseModel):
    lineage_id: str
    test_name: str
    file_path: str
    skip_reason: str | None = None
    is_platform_specific: bool = False
    last_seen_commit: str


class SnapshotHistoryEntry(BaseModel):
    snapshot_ref: str
    test_name: str
    file_path: str
    commit_sha: str


def classify_deletion_context(message: str | None) -> tuple[str, EpistemicClass, bool]:
    """Classify deletion reason strictly from explicit documentary evidence.

    Generic messages such as 'cleanup tests' never establish redundancy.
    """
    if not message or not message.strip():
        return ("UNKNOWN_REASON", EpistemicClass.UNKNOWN, False)

    text = message.strip()
    if re.fullmatch(
        r"(?:chore|test|refactor)?(?:\([^)]*\))?:?\s*(?:clean\s*up|cleanup)\s*(?:tests?|suite)?\.?",
        text,
        re.I,
    ):
        return ("DOCUMENTED_UNCATEGORIZED", EpistemicClass.DOCUMENTED, True)

    for category, pattern in _DOCUMENTED_PATTERNS:
        if pattern.search(text):
            return (category, EpistemicClass.DOCUMENTED, False)

    return ("DOCUMENTED_UNCATEGORIZED", EpistemicClass.DOCUMENTED, False)


def build_graveyard(
    lineages: list[TestLineageRecord],
    versions: list[TestVersionRecord],
    events: list[TestEventRecord],
    commits: list[CommitRecord] | None = None,
) -> list[GraveyardEntry]:
    """Construct the deleted-test graveyard without inflating counts with renames/moves."""
    ver_by_id = {v.id: v for v in versions}
    commit_by_sha = {c.sha: c for c in (commits or [])}
    delete_events = {
        e.lineage_id: e
        for e in events
        if e.event_type == TestEventType.TEST_DELETED and e.lineage_id
    }

    entries: list[GraveyardEntry] = []
    for lin in lineages:
        if lin.status != "deleted":
            continue
        evt = delete_events.get(lin.id)
        last_ver = ver_by_id.get(lin.version_ids[-1]) if lin.version_ids else None
        del_sha = lin.deleted_commit or (evt.after_revision if evt else None)
        commit = commit_by_sha.get(del_sha) if del_sha else None
        msg = f"{commit.subject}\n{commit.body}".strip() if commit else None
        category, ep_class, is_generic = classify_deletion_context(msg)

        entries.append(
            GraveyardEntry(
                lineage_id=lin.id,
                original_name=lin.canonical_name,
                last_known_path=last_ver.file_path if last_ver else "",
                framework=lin.framework,
                deletion_status="confirmed_deletion",
                introduced_commit=lin.introduced_commit,
                last_active_commit=lin.last_active_commit,
                deletion_commit=del_sha,
                historical_assertions=[a.expression for a in last_ver.assertions]
                if last_ver
                else [],
                referenced_symbols=list(last_ver.referenced_symbols) if last_ver else [],
                deletion_category=category,
                deletion_evidence_class=ep_class,
                commit_subject=commit.subject if commit else None,
                is_generic_message=is_generic,
            )
        )
    return entries


def build_disablement_observatory(
    lineages: list[TestLineageRecord],
    versions: list[TestVersionRecord],
) -> list[DisablementEntry]:
    """Identify disabled/skipped tests while flagging platform-specific skips."""
    ver_by_id = {v.id: v for v in versions}
    platform_re = re.compile(
        r"\b(win32|windows|linux|darwin|macos|posix|platform|sys\.platform)\b", re.I
    )
    out: list[DisablementEntry] = []
    for lin in lineages:
        if lin.status != "disabled" or not lin.version_ids:
            continue
        last_ver = ver_by_id.get(lin.version_ids[-1])
        if not last_ver:
            continue
        reason = last_ver.skip_reason
        out.append(
            DisablementEntry(
                lineage_id=lin.id,
                test_name=lin.canonical_name,
                file_path=last_ver.file_path,
                skip_reason=reason,
                is_platform_specific=bool(reason and platform_re.search(reason)),
                last_seen_commit=last_ver.commit_sha,
            )
        )
    return out


def build_snapshot_history(versions: list[TestVersionRecord]) -> list[SnapshotHistoryEntry]:
    """Collect historical snapshot expectations across parsed test versions."""
    entries: list[SnapshotHistoryEntry] = []
    for ver in versions:
        for ref in ver.snapshot_refs:
            entries.append(
                SnapshotHistoryEntry(
                    snapshot_ref=ref,
                    test_name=ver.qualified_name,
                    file_path=ver.file_path,
                    commit_sha=ver.commit_sha,
                )
            )
    return entries
