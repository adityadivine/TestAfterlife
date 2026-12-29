"""Unit tests for deterministic historical test genealogy reconstruction."""

from testafterlife.contracts.enums import EpistemicClass, TestEventType
from testafterlife.discovery.service import discover_tests_in_source
from testafterlife.genealogy.service import RevisionSnapshot, reconstruct_genealogy


def _snap(
    commit: str,
    file_path: str,
    source: str,
    renames: dict[str, str] | None = None,
) -> RevisionSnapshot:
    versions = discover_tests_in_source(
        source,
        repository_id="repo-1",
        commit_sha=commit,
        file_path=file_path,
    )
    return RevisionSnapshot(commit_sha=commit, versions=versions, file_renames=renames or {})


def test_rename_is_not_counted_as_delete_and_add() -> None:
    s1 = _snap("c1", "tests/test_a.py", "def test_old_name():\n    assert calc(2) == 4\n")
    s2 = _snap("c2", "tests/test_a.py", "def test_new_name():\n    assert calc(2) == 4\n")

    res = reconstruct_genealogy("repo-1", [s1, s2])
    evt_types = [e.event_type for e in res.events]
    assert TestEventType.TEST_RENAMED in evt_types
    assert TestEventType.TEST_DELETED not in evt_types
    assert len(res.lineages) == 1
    assert res.lineages[0].status == "active"


def test_git_file_move_is_preserved() -> None:
    s1 = _snap("c1", "tests/test_a.py", "def test_pay():\n    assert pay(10) == 10\n")
    s2 = _snap(
        "c2",
        "tests/billing/test_a.py",
        "def test_pay():\n    assert pay(10) == 10\n",
        renames={"tests/test_a.py": "tests/billing/test_a.py"},
    )
    res = reconstruct_genealogy("repo-1", [s1, s2])
    assert any(e.event_type == TestEventType.TEST_MOVED for e in res.events)
    assert not any(e.event_type == TestEventType.TEST_DELETED for e in res.events)


def test_disable_reenable_delete_and_reintroduce() -> None:
    s1 = _snap("c1", "tests/t.py", "def test_x():\n    assert f() == 1\n")
    s2 = _snap(
        "c2",
        "tests/t.py",
        "import pytest\n@pytest.mark.skip\ndef test_x():\n    assert f() == 1\n",
    )
    s3 = _snap("c3", "tests/t.py", "def test_x():\n    assert f() == 1\n")
    s4 = _snap("c4", "tests/t.py", "")
    s5 = _snap("c5", "tests/t.py", "def test_x():\n    assert f() == 1\n")

    res = reconstruct_genealogy("repo-1", [s1, s2, s3, s4, s5])
    types = [e.event_type for e in res.events]
    assert TestEventType.TEST_DISABLED in types
    assert TestEventType.TEST_REENABLED in types
    assert TestEventType.TEST_DELETED in types
    assert TestEventType.TEST_REINTRODUCED in types
    assert res.lineages[0].status == "reintroduced"


def test_ambiguous_duplicate_normalized_body_stays_ambiguous() -> None:
    s1 = _snap("c1", "tests/t.py", "def test_orig():\n    assert check(1) == True\n")
    s2 = _snap(
        "c2",
        "tests/t.py",
        (
            "def test_copy_a():\n    assert check(1) == True\n\n"
            "def test_copy_b():\n    assert check(1) == True\n"
        ),
    )
    res = reconstruct_genealogy("repo-1", [s1, s2])
    assert res.lineages[0].status == "ambiguous"
    assert any(edge.ambiguous for edge in res.lineages[0].edges)
    assert any(
        edge.epistemic_class == EpistemicClass.HEURISTIC_MATCH
        for edge in res.lineages[0].edges
    )


def test_many_to_one_merge_candidate_detected() -> None:
    s1 = _snap(
        "c1",
        "tests/t.py",
        (
            "def test_part_a():\n    assert calc(1) == 2\n\n"
            "def test_part_b():\n    assert calc(2) == 4\n"
        ),
    )
    s2 = _snap(
        "c2",
        "tests/t.py",
        "def test_combined():\n    assert calc(1) == 2\n    assert calc(2) == 4\n",
    )
    res = reconstruct_genealogy("repo-1", [s1, s2])
    evt_types = [e.event_type for e in res.events]
    assert TestEventType.TEST_MERGED in evt_types
    assert TestEventType.TEST_DELETED not in evt_types
