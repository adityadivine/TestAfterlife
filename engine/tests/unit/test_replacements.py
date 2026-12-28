"""Unit tests for multi-signal replacement candidate detection."""

from testafterlife.contracts.enums import EpistemicClass, ReplacementClass
from testafterlife.discovery.service import discover_tests_in_source
from testafterlife.replacements.detector import find_replacement_candidates


def test_exact_structural_and_documented_replacement() -> None:
    deleted = discover_tests_in_source(
        "def test_old():\n    assert calc(2) == 4\n",
        repository_id="r",
        commit_sha="c1",
        file_path="tests/old.py",
    )[0]
    exact = discover_tests_in_source(
        "def test_new_copy():\n    assert calc(2) == 4\n",
        repository_id="r",
        commit_sha="c2",
        file_path="tests/new.py",
    )[0]
    unrelated = discover_tests_in_source(
        "def test_unrelated():\n    assert render() == 'ok'\n",
        repository_id="r",
        commit_sha="c2",
        file_path="tests/other.py",
    )[0]

    cands = find_replacement_candidates(deleted, [exact, unrelated])
    assert len(cands) == 1
    assert cands[0].classification == ReplacementClass.EXACT_STRUCTURAL_MATCH

    doc_cands = find_replacement_candidates(
        deleted,
        [unrelated],
        documented_replacement_names={"test_unrelated"},
    )
    assert doc_cands[0].classification == ReplacementClass.DOCUMENTED_REPLACEMENT
    assert doc_cands[0].epistemic_class == EpistemicClass.DOCUMENTED


def test_partial_candidate_and_no_candidate() -> None:
    deleted = discover_tests_in_source(
        "def test_auth(client):\n"
        "    assert verify_token(client) == True\n"
        "    assert check_exp() == 1\n",
        repository_id="r",
        commit_sha="c1",
        file_path="tests/auth.py",
    )[0]
    partial = discover_tests_in_source(
        "def test_token_ok(client):\n    assert verify_token(client) == True\n",
        repository_id="r",
        commit_sha="c2",
        file_path="tests/security.py",
    )[0]
    unrelated = discover_tests_in_source(
        "def test_math():\n    assert add(1, 2) == 3\n",
        repository_id="r",
        commit_sha="c2",
        file_path="tests/math.py",
    )[0]

    cands = find_replacement_candidates(deleted, [partial, unrelated])
    assert len(cands) == 1
    assert cands[0].classification in {
        ReplacementClass.PARTIAL_REPLACEMENT_CANDIDATE,
        ReplacementClass.STRONG_REPLACEMENT_CANDIDATE,
    }
    assert cands[0].epistemic_class == EpistemicClass.HEURISTIC_MATCH
    assert find_replacement_candidates(deleted, [unrelated]) == []
