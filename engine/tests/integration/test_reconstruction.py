"""Integration tests for historical test reconstruction and static compatibility analysis."""

from __future__ import annotations

import subprocess
from pathlib import Path

from testafterlife.compatibility.analyzer import analyze_compatibility
from testafterlife.contracts.enums import CompatibilityStatus
from testafterlife.transplantation.reconstruct import reconstruct_test_artifact


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def test_reconstruct_and_compatibility_with_removed_api(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Test")
    _git(repo, "config", "user.email", "test@example.com")

    (repo / "billing.py").write_text("def legacy_tax(x):\n    return x * 0.1\n", encoding="utf-8")
    (repo / "tests").mkdir()
    (repo / "tests" / "conftest.py").write_text("SAMPLE = 100\n", encoding="utf-8")
    (repo / "tests" / "test_billing.py").write_text(
        "from billing import legacy_tax\n\ndef test_tax():\n    assert legacy_tax(100) == 10\n",
        encoding="utf-8",
    )
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "feat: initial billing and test")
    c1 = _git(repo, "rev-parse", "HEAD")

    # Remove legacy_tax and test in c2.
    (repo / "billing.py").write_text("def modern_tax(x):\n    return x * 0.2\n", encoding="utf-8")
    _git(repo, "add", "billing.py")
    _git(repo, "rm", "tests/test_billing.py")
    _git(repo, "commit", "-m", "feat: replace legacy_tax")
    c2 = _git(repo, "rev-parse", "HEAD")

    art = reconstruct_test_artifact(
        repo,
        repository_id="r1",
        source_revision=c1,
        test_file_path="tests/test_billing.py",
    )
    assert not art.incomplete
    paths = {f.path for f in art.files}
    assert {"tests/test_billing.py", "tests/conftest.py", "billing.py"} <= paths
    assert art.artifact_digest.startswith("sha256:")

    # Compatible with c1, TARGET_API_REMOVED against c2.
    assert analyze_compatibility(repo, art, c1).status == CompatibilityStatus.COMPATIBLE
    c2_compat = analyze_compatibility(repo, art, c2)
    assert c2_compat.status == CompatibilityStatus.TARGET_API_REMOVED
    assert "billing.py::legacy_tax" in c2_compat.missing_symbols

    # Requesting a missing required helper marks artifact incomplete.
    incomplete = reconstruct_test_artifact(
        repo,
        repository_id="r1",
        source_revision=c1,
        test_file_path="tests/test_billing.py",
        required_helpers=["fixtures/missing.json"],
    )
    assert incomplete.incomplete is True
    assert (
        analyze_compatibility(repo, incomplete, c1).status == CompatibilityStatus.SOURCE_INCOMPLETE
    )
