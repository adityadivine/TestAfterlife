"""Bounded, merge-aware repository history traversal and historical file retrieval."""

from __future__ import annotations

from pathlib import Path

import networkx as nx

from testafterlife.contracts.enums import HistoryScope
from testafterlife.git.runner import (
    GitCommandError,
    run_git,
    validate_repo_path,
    validate_repo_relative_path,
    validate_revision,
)
from testafterlife.history.models import CommitRecord, FileChange, HistoryTraversalResult

_FIELD_SEP = "\x1f"
_RECORD_SEP = "\x1e"


def is_shallow_repository(repo_path: Path) -> bool:
    proc = run_git(repo_path, ["rev-parse", "--is-shallow-repository"], check=False)
    return proc.returncode == 0 and proc.stdout.strip() == "true"


def resolve_revision(repo_path: Path | str, rev: str = "HEAD") -> str:
    """Resolve a revision expression to a full commit SHA."""
    validated_repo = validate_repo_path(repo_path)
    validated_rev = validate_revision(rev)
    proc = run_git(validated_repo, ["rev-parse", "--verify", f"{validated_rev}^{{commit}}"])
    return proc.stdout.strip()


def list_branches_and_tags(repo_path: Path | str) -> dict[str, list[str]]:
    validated_repo = validate_repo_path(repo_path)
    branches_proc = run_git(
        validated_repo,
        ["for-each-ref", "--format=%(refname:short)", "refs/heads"],
    )
    tags_proc = run_git(
        validated_repo,
        ["for-each-ref", "--format=%(refname:short)", "refs/tags"],
    )
    return {
        "branches": [line for line in branches_proc.stdout.splitlines() if line],
        "tags": [line for line in tags_proc.stdout.splitlines() if line],
    }


def _parse_name_status_lines(lines: list[str]) -> list[FileChange]:
    changes: list[FileChange] = []
    for line in lines:
        if not line.strip():
            continue
        parts = line.split("\t")
        code = parts[0]
        if code.startswith(("R", "C")) and len(parts) >= 3:
            sim_raw = code[1:]
            similarity = int(sim_raw) if sim_raw.isdigit() else None
            changes.append(
                FileChange(
                    status=code[0],
                    old_path=parts[1],
                    path=parts[2],
                    similarity=similarity,
                )
            )
        elif len(parts) >= 2:
            changes.append(FileChange(status=code[0], path=parts[1]))
    return changes


def traverse_history(
    repo_path: Path | str,
    *,
    scope: HistoryScope = HistoryScope.FIRST_PARENT,
    ref: str = "HEAD",
    max_commits: int = 200,
    include_changes: bool = True,
) -> HistoryTraversalResult:
    """Traverse repository history safely within an explicit commit budget."""
    validated_repo = validate_repo_path(repo_path)
    validated_ref = validate_revision(ref)
    if max_commits < 1:
        raise ValueError("max_commits must be >= 1")

    shallow = is_shallow_repository(validated_repo)
    limitations: list[str] = []
    if shallow:
        limitations.append("Repository is a shallow clone; earlier history is unavailable.")

    # Request max_commits + 1 to detect truncation accurately.
    fmt = _FIELD_SEP.join(["%H", "%P", "%an", "%ae", "%aI", "%cI", "%s", "%b"])
    args = [
        "log",
        f"--max-count={max_commits + 1}",
        f"--pretty=format:{_RECORD_SEP}{fmt}",
        "--topo-order",
    ]
    if scope == HistoryScope.FIRST_PARENT:
        args.append("--first-parent")
    elif scope == HistoryScope.FULL:
        args.append("--all")

    if include_changes:
        args.extend(["--name-status", "--find-renames", "-m"])

    if scope != HistoryScope.FULL:
        args.append(validated_ref)

    proc = run_git(validated_repo, args, timeout=60)
    raw_records = [r for r in proc.stdout.split(_RECORD_SEP) if r.strip()]

    commits: list[CommitRecord] = []
    seen_shas: set[str] = set()
    for raw in raw_records:
        # Format header may be followed by blank line and name-status lines.
        header_and_body = raw.split("\n")
        first_line = header_and_body[0]
        fields = first_line.split(_FIELD_SEP)
        if len(fields) < 7:
            continue
        sha = fields[0].strip()
        if sha in seen_shas:
            # With -m on merge commits, Git emits multiple entries for the same SHA;
            # merge their change sets only when absent.
            continue
        seen_shas.add(sha)
        parents = [p for p in fields[1].split() if p]
        author_name = fields[2]
        author_email = fields[3]
        authored_at = fields[4]
        committed_at = fields[5]
        subject = fields[6]
        body_tail = fields[7] if len(fields) > 7 else ""

        change_lines: list[str] = []
        body_lines = [body_tail] if body_tail else []
        in_changes = False
        for line in header_and_body[1:]:
            if not in_changes and "\t" in line and line[0] in "AMDRCTU":
                in_changes = True
            if in_changes:
                change_lines.append(line)
            elif line.strip():
                body_lines.append(line)

        commits.append(
            CommitRecord(
                sha=sha,
                parents=parents,
                author_name=author_name,
                author_email=author_email,
                authored_at=authored_at,
                committed_at=committed_at,
                subject=subject,
                body="\n".join(body_lines).strip(),
                changes=_parse_name_status_lines(change_lines) if include_changes else [],
            )
        )

    truncated = len(commits) > max_commits
    if truncated:
        commits = commits[:max_commits]
        limitations.append(f"History traversal reached max_commits={max_commits} budget.")

    return HistoryTraversalResult(
        repo_path=str(validated_repo),
        scope=scope,
        ref=validated_ref,
        is_shallow=shallow,
        truncated=truncated,
        max_commits=max_commits,
        commits=commits,
        limitations=limitations,
    )


def get_file_at_revision(
    repo_path: Path | str,
    revision: str,
    rel_path: str,
    *,
    max_bytes: int = 2_000_000,
) -> str | None:
    """Retrieve exact file contents from a Git commit without touching the working tree.

    Returns None if the file does not exist at the specified revision.
    Never substitutes current working tree contents.
    """
    validated_repo = validate_repo_path(repo_path)
    validated_rev = validate_revision(revision)
    validated_path = validate_repo_relative_path(rel_path)

    proc = run_git(
        validated_repo,
        ["show", "--no-ext-diff", "--no-textconv", f"{validated_rev}:{validated_path}"],
        check=False,
    )
    if proc.returncode != 0:
        stderr = proc.stderr.lower()
        if "does not exist" in stderr or "exists on disk, but not in" in stderr:
            return None
        if "bad revision" in stderr or "unknown revision" in stderr:
            raise GitCommandError(f"Unavailable revision {validated_rev!r}: {proc.stderr.strip()}")
        return None
    if len(proc.stdout.encode("utf-8")) > max_bytes:
        raise ValueError(f"Historical file {validated_path!r} exceeds max_bytes={max_bytes}.")
    return proc.stdout


def list_files_at_revision(
    repo_path: Path | str,
    revision: str,
    *,
    suffixes: tuple[str, ...] | None = None,
) -> list[str]:
    """List tracked repository-relative paths at a specific commit."""
    validated_repo = validate_repo_path(repo_path)
    validated_rev = validate_revision(revision)
    proc = run_git(validated_repo, ["ls-tree", "-r", "--name-only", validated_rev])
    files = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    if suffixes:
        return [f for f in files if f.endswith(suffixes)]
    return files


def build_commit_graph(commits: list[CommitRecord]) -> nx.DiGraph[str]:
    """Build a directed commit graph (child -> parent)."""
    graph: nx.DiGraph[str] = nx.DiGraph()
    for commit in commits:
        graph.add_node(commit.sha, subject=commit.subject, authored_at=commit.authored_at)
        for parent in commit.parents:
            graph.add_edge(commit.sha, parent)
    return graph
