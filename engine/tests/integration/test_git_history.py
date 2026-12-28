"""Real Git integration tests for hardened runner and bounded history traversal."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from testafterlife.contracts.enums import HistoryScope
from testafterlife.git.runner import (
    GitSecurityError,
    validate_remote_url,
    validate_repo_relative_path,
    validate_revision,
)
from testafterlife.history.service import (
    build_commit_graph,
    get_file_at_revision,
    list_files_at_revision,
    resolve_revision,
    traverse_history,
)


def _git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )
    return proc.stdout.strip()


@pytest.fixture()
def synthetic_repo(tmp_path: Path) -> dict[str, str | Path]:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Test User")
    _git(repo, "config", "user.email", "test@example.com")

    (repo / "src").mkdir()
    (repo / "tests").mkdir()
    (repo / "src" / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    (repo / "tests" / "test_calc.py").write_text(
        "def test_add():\n    assert 1 + 1 == 2\n", encoding="utf-8"
    )
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "feat: initial commit")
    c1 = _git(repo, "rev-parse", "HEAD")

    # Rename test file
    _git(repo, "mv", "tests/test_calc.py", "tests/test_calculator.py")
    _git(repo, "commit", "-m", "refactor: rename calc test file")
    c2 = _git(repo, "rev-parse", "HEAD")

    # Branch-specific deletion (must NOT appear as deleted on main first-parent)
    _git(repo, "checkout", "-b", "abandoned-experiment")
    _git(repo, "rm", "tests/test_calculator.py")
    _git(repo, "commit", "-m", "chore: delete test on abandoned branch")
    c_branch = _git(repo, "rev-parse", "HEAD")

    _git(repo, "checkout", "main")
    (repo / "tests" / "test_extra.py").write_text(
        "def test_extra():\n    assert True\n", encoding="utf-8"
    )
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "test: add extra test on main")
    c3 = _git(repo, "rev-parse", "HEAD")

    return {"path": repo, "c1": c1, "c2": c2, "c3": c3, "c_branch": c_branch}


def test_traverse_first_parent_excludes_abandoned_branch(
    synthetic_repo: dict[str, str | Path],
) -> None:
    repo = Path(synthetic_repo["path"])
    res = traverse_history(repo, scope=HistoryScope.FIRST_PARENT, ref="main", max_commits=50)
    shas = [c.sha for c in res.commits]
    assert synthetic_repo["c1"] in shas
    assert synthetic_repo["c2"] in shas
    assert synthetic_repo["c3"] in shas
    assert synthetic_repo["c_branch"] not in shas
    assert not res.truncated

    # Verify rename detection in c2
    c2_rec = next(c for c in res.commits if c.sha == synthetic_repo["c2"])
    assert any(
        ch.status == "R"
        and ch.old_path == "tests/test_calc.py"
        and ch.path == "tests/test_calculator.py"
        for ch in c2_rec.changes
    )


def test_traverse_full_includes_abandoned_branch(synthetic_repo: dict[str, str | Path]) -> None:
    repo = Path(synthetic_repo["path"])
    res = traverse_history(repo, scope=HistoryScope.FULL, max_commits=50)
    shas = [c.sha for c in res.commits]
    assert synthetic_repo["c_branch"] in shas


def test_history_truncation_budget(synthetic_repo: dict[str, str | Path]) -> None:
    repo = Path(synthetic_repo["path"])
    res = traverse_history(repo, scope=HistoryScope.FIRST_PARENT, ref="main", max_commits=2)
    assert len(res.commits) == 2
    assert res.truncated is True
    assert any("max_commits=2" in msg for msg in res.limitations)


def test_historical_file_retrieval_never_uses_working_tree(
    synthetic_repo: dict[str, str | Path],
) -> None:
    repo = Path(synthetic_repo["path"])
    old_content = get_file_at_revision(repo, str(synthetic_repo["c1"]), "tests/test_calc.py")
    assert old_content is not None and "assert 1 + 1 == 2" in old_content
    # File was renamed away in c3, so requesting old path at c3 returns None
    assert get_file_at_revision(repo, str(synthetic_repo["c3"]), "tests/test_calc.py") is None
    # Original repo working tree remains clean
    assert _git(repo, "status", "--porcelain") == ""


def test_list_files_and_graph_and_resolve(synthetic_repo: dict[str, str | Path]) -> None:
    repo = Path(synthetic_repo["path"])
    assert resolve_revision(repo, "main") == synthetic_repo["c3"]
    files = list_files_at_revision(repo, str(synthetic_repo["c3"]), suffixes=(".py",))
    assert "tests/test_calculator.py" in files
    assert "tests/test_calc.py" not in files

    res = traverse_history(repo, scope=HistoryScope.FIRST_PARENT, ref="main", max_commits=10)
    graph = build_commit_graph(res.commits)
    assert graph.has_edge(str(synthetic_repo["c3"]), str(synthetic_repo["c2"]))
    assert graph.has_edge(str(synthetic_repo["c2"]), str(synthetic_repo["c1"]))


def test_security_validators_reject_unsafe_inputs() -> None:
    with pytest.raises(GitSecurityError):
        validate_repo_relative_path("../secret")
    with pytest.raises(GitSecurityError):
        validate_repo_relative_path("/etc/passwd")
    with pytest.raises(GitSecurityError):
        validate_repo_relative_path("--exec=id")
    with pytest.raises(GitSecurityError):
        validate_revision("--all")
    with pytest.raises(GitSecurityError):
        validate_remote_url("file:///etc/passwd")
    with pytest.raises(GitSecurityError):
        validate_remote_url("https://user:token@github.com/org/repo.git")
    assert validate_remote_url("https://github.com/adityadivine/TestAfterlife")
