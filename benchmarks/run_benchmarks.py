"""Reproducible synthetic benchmark runner for TestAfterlife.

All reported metrics are measured directly against labeled synthetic cases.
Synthetic results must never be generalized to the open-source ecosystem.
"""

from __future__ import annotations

import json
import tempfile
import time
from pathlib import Path

from testafterlife.ai.chains.grounded_qa import validate_citations
from testafterlife.ai.retrieval.hybrid_index import HybridEvidenceIndex
from testafterlife.assertions.analyzer import compare_assertions
from testafterlife.contracts.enums import AssertionStrengthClass, ReplacementClass, TestEventType
from testafterlife.contracts.models import AssertionRecord
from testafterlife.discovery.service import discover_tests_in_source
from testafterlife.genealogy.service import RevisionSnapshot, reconstruct_genealogy
from testafterlife.replacements.detector import find_replacement_candidates


def _a(expr: str, lang: str = "python") -> AssertionRecord:
    return AssertionRecord(
        id=f"a-{hash(expr)}",
        test_version_id="tv",
        kind="assert",
        expression=expr,
        fingerprint=f"fp-{hash(expr)}",
        language=lang,
    )


def run_all_benchmarks() -> dict[str, object]:
    t0 = time.perf_counter()

    # 1. Discovery benchmark (labeled synthetic cases).
    py_src = (
        "def test_one():\n    assert a() == 1\n\n"
        "def test_two():\n    assert b() == 2\n"
    )
    js_src = (
        'import { it, expect } from "vitest";\n'
        'it("checks", () => { expect(x()).toBe(1); });\n'
    )
    py_found = discover_tests_in_source(py_src, repository_id="b", commit_sha="c1", file_path="tests/t.py")
    js_found = discover_tests_in_source(js_src, repository_id="b", commit_sha="c1", file_path="src/t.test.ts")
    discovery = {
        "expected": 3,
        "discovered": len(py_found) + len(js_found),
        "exact_match": (len(py_found) == 2 and len(js_found) == 1),
    }

    # 2. Genealogy benchmark (rename must not produce TEST_DELETED).
    s1 = RevisionSnapshot("c1", discover_tests_in_source("def test_old():\n    assert f() == 1\n", repository_id="b", commit_sha="c1", file_path="tests/t.py"))
    s2 = RevisionSnapshot("c2", discover_tests_in_source("def test_new():\n    assert f() == 1\n", repository_id="b", commit_sha="c2", file_path="tests/t.py"))
    gen = reconstruct_genealogy("b", [s1, s2])
    evt_types = [e.event_type for e in gen.events]
    genealogy = {
        "rename_detected": TestEventType.TEST_RENAMED in evt_types,
        "false_deletion": TestEventType.TEST_DELETED in evt_types,
    }

    # 3. Assertion strength benchmark (including NaN / approx counterexamples).
    assertion_cases = [
        (_a("x == 201"), _a("x < 400"), AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN),
        (_a("len(xs) == 3"), _a("len(xs) >= 1"), AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN),
        (_a("pytest.raises(KeyError)"), _a("pytest.raises(LookupError)"), AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN),
        (_a("a === 1", "javascript"), _a("a == 1", "javascript"), AssertionStrengthClass.INCOMPARABLE),
        (_a("x == float('nan')"), _a("x < 400"), AssertionStrengthClass.INCOMPARABLE),
        (_a("x == pytest.approx(1.0)"), _a("x == 1.0"), AssertionStrengthClass.INCOMPARABLE),
        (_a("custom(x)"), _a("other(x)"), AssertionStrengthClass.UNKNOWN),
    ]
    a_correct = sum(1 for b, a, exp in assertion_cases if compare_assertions(b, a).classification == exp)
    assertions = {"cases": len(assertion_cases), "correct": a_correct}

    # 4. Replacement detection benchmark.
    d_ver = discover_tests_in_source("def test_del():\n    assert calc(1) == 1\n", repository_id="b", commit_sha="c1", file_path="tests/a.py")[0]
    e_ver = discover_tests_in_source("def test_rep():\n    assert calc(1) == 1\n", repository_id="b", commit_sha="c2", file_path="tests/b.py")[0]
    u_ver = discover_tests_in_source("def test_unr():\n    assert render() == 0\n", repository_id="b", commit_sha="c2", file_path="tests/c.py")[0]
    cands = find_replacement_candidates(d_ver, [e_ver, u_ver])
    replacements = {
        "top_is_exact_structural": bool(cands and cands[0].classification == ReplacementClass.EXACT_STRUCTURAL_MATCH),
        "false_positive_unrelated": any("test_unr" in c.candidate_name for c in cands),
    }

    # 5. RAG historical cutoff & fabricated citation benchmark.
    with tempfile.TemporaryDirectory() as tmp:
        idx = HybridEvidenceIndex(Path(tmp) / "bench.sqlite")
        idx.index_document(
            evidence_id="ev-2022",
            repository_id="b",
            evidence_type="test_source",
            source_path="tests/a.py",
            text="session token expired",
            source_timestamp="2022-01-01T00:00:00Z",
        )
        idx.index_document(
            evidence_id="ev-2026",
            repository_id="b",
            evidence_type="experiment_result",
            source_path="exp/1.json",
            text="session token expired failed",
            source_timestamp="2026-01-01T00:00:00Z",
        )
        hits = idx.search(
            "session token",
            repository_id="b",
            historical_cutoff="2023-01-01T00:00:00Z",
            exclude_present_day_experiments=True,
        )
        cit = validate_citations(["ev-2022", "ev-fabricated"], hits)
        idx.close()
    rag = {
        "temporal_leakage_detected": any(h.chunk.evidence_id == "ev-2026" for h in hits),
        "fabricated_citation_rejected": "ev-fabricated" in cit.fabricated_citations,
    }

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    return {
        "dataset": "synthetic_labeled_v1",
        "disclaimer": "Synthetic benchmark results only; do not generalize to real-world open-source repositories.",
        "duration_ms": elapsed_ms,
        "discovery": discovery,
        "genealogy": genealogy,
        "assertions": assertions,
        "replacements": replacements,
        "rag": rag,
    }


if __name__ == "__main__":
    print(json.dumps(run_all_benchmarks(), indent=2))
