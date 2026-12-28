"""Models for repository commit history and file transitions."""

from __future__ import annotations

from pydantic import BaseModel, Field

from testafterlife.contracts.enums import HistoryScope


class FileChange(BaseModel):
    status: str  # "A" | "M" | "D" | "R" | "C" | "T" | other
    path: str
    old_path: str | None = None
    similarity: int | None = None


class CommitRecord(BaseModel):
    sha: str
    parents: list[str] = Field(default_factory=list)
    author_name: str
    author_email: str
    authored_at: str
    committed_at: str
    subject: str
    body: str = ""
    changes: list[FileChange] = Field(default_factory=list)


class HistoryTraversalResult(BaseModel):
    repo_path: str
    scope: HistoryScope
    ref: str
    is_shallow: bool = False
    truncated: bool = False
    max_commits: int
    commits: list[CommitRecord] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
