"""Hardened Git subprocess wrapper.

Never interpolates untrusted input into shell strings, never uses shell=True,
disables hooks/filters/external diffs/credential helpers, and rejects unsafe paths
and leading-dash option injections.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

_SAFE_REV_RE = re.compile(r"^[A-Za-z0-9._/\-~^:@{}]+$")

_HARDENED_GIT_CONFIG = [
    "-c",
    "core.hooksPath=/dev/null",
    "-c",
    "core.fsmonitor=false",
    "-c",
    "diff.external=",
    "-c",
    "credential.helper=",
    "-c",
    "protocol.file.allow=never",
    "-c",
    "core.autocrlf=false",
]


class GitSecurityError(ValueError):
    """Raised when a Git invocation fails safety validation."""


class GitCommandError(RuntimeError):
    """Raised when a Git subprocess exits with an error."""


def validate_repo_path(repo_path: Path | str) -> Path:
    """Validate that a local repository path exists and contains a Git directory."""
    resolved = Path(repo_path).expanduser().resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise GitSecurityError(f"Repository path does not exist or is not a directory: {resolved}")
    if not ((resolved / ".git").exists() or (resolved / "HEAD").is_file()):
        raise GitSecurityError(f"Path is not a Git repository: {resolved}")
    return resolved


def validate_remote_url(url: str) -> str:
    """Validate that a remote repository URL uses an allowed scheme without embedded creds."""
    parsed = urlparse(url)
    if parsed.scheme not in {"https", "http"}:
        raise GitSecurityError(f"Disallowed remote URL scheme: {parsed.scheme!r}")
    if parsed.username or parsed.password:
        raise GitSecurityError("Remote URL must not embed credentials.")
    if not parsed.netloc:
        raise GitSecurityError("Remote URL is missing host.")
    return url


def validate_revision(rev: str) -> str:
    """Reject empty, option-like, or malformed revision strings."""
    if not rev or rev.startswith("-") or rev.startswith(".."):
        raise GitSecurityError(f"Unsafe Git revision: {rev!r}")
    if not _SAFE_REV_RE.match(rev):
        raise GitSecurityError(f"Unsafe characters in Git revision: {rev!r}")
    return rev


def validate_repo_relative_path(path: str) -> str:
    """Reject absolute paths, backslashes, NUL bytes, and parent directory escapes."""
    if not path or "\x00" in path or path.startswith("-"):
        raise GitSecurityError(f"Unsafe repository-relative path: {path!r}")
    normalized = path.replace("\\", "/")
    posix = PurePosixPath(normalized)
    if posix.is_absolute() or ".." in posix.parts:
        raise GitSecurityError(f"Path traversal rejected: {path!r}")
    return posix.as_posix()


def run_git(
    repo_path: Path,
    args: list[str],
    *,
    timeout: int = 30,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    """Execute a hardened Git command inside repo_path without mutating it."""
    env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": os.environ.get("HOME", os.environ.get("USERPROFILE", "")),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ATTR_NOSYSTEM": "1",
        "LC_ALL": "C",
    }
    cmd = ["git", *_HARDENED_GIT_CONFIG, *args]
    try:
        proc = subprocess.run(
            cmd,
            cwd=repo_path,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            shell=False,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise GitCommandError(f"Git command timed out after {timeout}s: {args[0]}") from exc
    if check and proc.returncode != 0:
        raise GitCommandError(
            f"Git command failed ({proc.returncode}): git {' '.join(args[:4])}: "
            f"{proc.stderr.strip()}"
        )
    return proc
