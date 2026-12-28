"""Unit tests for test graveyard, deletion context, disablement observatory, and snapshots."""

from testafterlife.contracts.enums import EpistemicClass
from testafterlife.deletion.graveyard import (
    build_disablement_observatory,
    build_graveyard,
    build_snapshot_history,
    classify_deletion_context,
)
from testafterlife.discovery.service import discover_tests_in_source
from testafterlife.genealogy.service import RevisionSnapshot, reconstruct_genealogy
from testafterlife.history.models import CommitRecord


def test_generic_cleanup_commit_does_not_claim_redundancy() -> None:
    cat, ep, generic = classify_deletion_context("chore: cleanup tests")
    assert cat == "DOCUMENTED_UNCATEGORIZED"
    assert ep == EpistemicClass.DOCUMENTED
    assert generic is True

    cat2, ep2, generic2 = classify_deletion_context("test: remove flaky retry test")
    assert cat2 == "TEST_FLAKY"
    assert ep2 == EpistemicClass.DOCUMENTED
    assert generic2 is False

    cat3, ep3, _ = classify_deletion_context(None)
    assert cat3 == "UNKNOWN_REASON"
    assert ep3 == EpistemicClass.UNKNOWN


def test_graveyard_excludes_renames_and_preserves_context() -> None:
    s1_src = (
        "def test_keep_renamed():\n    assert calc(1) == 1\n\n"
        "def test_removed_feature():\n    assert old_export() == 200\n"
    )
    s2_src = "def test_keep_renamed_v2():\n    assert calc(1) == 1\n"
    v1 = discover_tests_in_source(
        s1_src, repository_id="r", commit_sha="c1", file_path="tests/t.py"
    )
    v2 = discover_tests_in_source(
        s2_src, repository_id="r", commit_sha="c2", file_path="tests/t.py"
    )
    gen = reconstruct_genealogy(
        "r",
        [RevisionSnapshot("c1", v1), RevisionSnapshot("c2", v2)],
    )
    commits = [
        CommitRecord(
            sha="c2",
            parents=["c1"],
            author_name="A",
            author_email="a@example.com",
            authored_at="2026-01-01T00:00:00Z",
            committed_at="2026-01-01T00:00:00Z",
            subject="feat: drop legacy export feature",
        )
    ]
    graveyard = build_graveyard(gen.lineages, v1 + v2, gen.events, commits)
    assert len(graveyard) == 1
    assert "test_removed_feature" in graveyard[0].original_name
    assert graveyard[0].deletion_category == "FEATURE_REMOVED"
    assert graveyard[0].historical_assertions == ["old_export() == 200"]


def test_disablement_and_snapshot_observatories() -> None:
    py_src = (
        "import pytest\n"
        "@pytest.mark.skip(reason='linux only syscall')\n"
        "def test_posix():\n    assert True\n"
    )
    py_vers = discover_tests_in_source(
        py_src, repository_id="r", commit_sha="c1", file_path="tests/p.py"
    )
    gen = reconstruct_genealogy("r", [RevisionSnapshot("c1", py_vers)])
    obs = build_disablement_observatory(gen.lineages, py_vers)
    assert len(obs) == 1
    assert obs[0].is_platform_specific is True

    js_vers = discover_tests_in_source(
        'import { it, expect } from "vitest";\n'
        'it("snap", () => { expect(x()).toMatchSnapshot(); });',
        repository_id="r",
        commit_sha="c1",
        file_path="src/s.test.ts",
    )
    snaps = build_snapshot_history(js_vers)
    assert len(snaps) == 1
