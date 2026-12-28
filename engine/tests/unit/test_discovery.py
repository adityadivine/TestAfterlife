"""Unit tests for Python and JS/TS framework detection and test discovery."""

from testafterlife.contracts.enums import Framework
from testafterlife.discovery.service import (
    DiscoveryCache,
    discover_tests_in_source,
    is_candidate_test_file,
)


def test_discover_pytest_with_parametrize_skip_and_xfail() -> None:
    source = '''
import pytest

@pytest.mark.parametrize("a,b", [(1, 2), (3, 4)])
def test_add(a, b, client):
    assert a + b > 0

@pytest.mark.skip(reason="legacy endpoint")
def test_old_export():
    assert export_v1() == 200

@pytest.mark.xfail
def test_known_issue():
    assert broken() == 42

class TestBilling:
    def test_rounding(self):
        assert round_amount(1.005) == 1.01
'''
    cache = DiscoveryCache()
    items = discover_tests_in_source(
        source,
        repository_id="repo-1",
        commit_sha="abc123",
        file_path="tests/test_billing.py",
        cache=cache,
    )
    names = {i.qualified_name for i in items}
    assert "tests/test_billing.py::test_add" in names
    assert "tests/test_billing.py::test_old_export" in names
    assert "tests/test_billing.py::test_known_issue" in names
    assert "tests/test_billing.py::TestBilling::test_rounding" in names

    by_name = {i.qualified_name: i for i in items}
    add_test = by_name["tests/test_billing.py::test_add"]
    assert add_test.framework == Framework.PYTEST
    assert add_test.parameterized is True
    assert add_test.parameter_count == 2
    assert "client" in add_test.fixtures

    skipped = by_name["tests/test_billing.py::test_old_export"]
    assert skipped.is_skipped is True
    assert skipped.skip_reason == "legacy endpoint"

    xfail = by_name["tests/test_billing.py::test_known_issue"]
    assert xfail.is_xfail is True

    # Cache hit returns identical objects
    cached = discover_tests_in_source(
        source,
        repository_id="repo-1",
        commit_sha="abc123",
        file_path="tests/test_billing.py",
        cache=cache,
    )
    assert cached == items


def test_discover_unittest_and_dynamic_unresolved() -> None:
    source = """
import unittest

class MathTests(unittest.TestCase):
    def test_equal(self):
        self.assertEqual(2 + 2, 4)

for idx in range(3):
    globals()[f"test_dyn_{idx}"] = lambda: None
"""
    items = discover_tests_in_source(
        source,
        repository_id="repo-1",
        commit_sha="def456",
        file_path="tests/test_math.py",
    )
    assert any(
        i.framework == Framework.UNITTEST and "MathTests::test_equal" in i.qualified_name
        for i in items
    )
    assert any(i.dynamic_unresolved for i in items)


def test_discover_vitest_and_node_test() -> None:
    vitest_src = """
import { describe, it, expect } from "vitest";

describe("auth", () => {
  it("rejects expired token", () => {
    expect(verifyToken("expired")).toBe(false);
  });

  it.skip("legacy snapshot", () => {
    expect(renderLegacy()).toMatchSnapshot();
  });
});
"""
    items = discover_tests_in_source(
        vitest_src,
        repository_id="repo-js",
        commit_sha="111",
        file_path="src/auth.test.ts",
    )
    assert len(items) == 2
    assert items[0].framework == Framework.VITEST
    assert len(items[0].assertions) == 1
    assert items[1].is_skipped is True
    assert len(items[1].snapshot_refs) == 1

    node_src = """
import test from "node:test";
import assert from "node:assert/strict";

test("adds numbers", () => {
  assert.equal(1 + 2, 3);
});
"""
    node_items = discover_tests_in_source(
        node_src,
        repository_id="repo-node",
        commit_sha="222",
        file_path="test/math.test.mjs",
    )
    assert len(node_items) == 1
    assert node_items[0].framework == Framework.NODE_TEST
    assert len(node_items[0].assertions) == 1


def test_candidate_file_filter() -> None:
    assert is_candidate_test_file("tests/test_api.py")
    assert is_candidate_test_file("src/utils.spec.ts")
    assert not is_candidate_test_file("src/main.py")
