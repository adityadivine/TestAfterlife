"""Unit tests for Tree-sitter AST-based JS/TS test discovery."""

from __future__ import annotations

from testafterlife.contracts.enums import Framework
from testafterlife.discovery.js_adapter import PARSER_VERSION, discover_js_tests


def test_treesitter_ignores_comments_and_strings() -> None:
    src = """
    import { describe, it, expect } from "vitest";
    // it("fake comment test", () => { expect(1).toBe(1); });
    const docs = `test("fake string test", () => {})`;
    describe("Billing", () => {
      it("calculates tax", () => {
        expect(tax(100)).toBe(18);
      });
      it.skip("skipped check", () => {
        expect(true).toBe(true);
      });
    });
    """
    tests = discover_js_tests(
        src,
        repository_id="repo-1",
        commit_sha="abc123",
        file_path="src/billing.test.ts",
    )
    assert len(tests) == 2
    assert all(t.provenance == PARSER_VERSION for t in tests)
    assert all(t.framework == Framework.VITEST for t in tests)
    names = [t.qualified_name for t in tests]
    assert "src/billing.test.ts::Billing > calculates tax" in names
    assert "src/billing.test.ts::Billing > skipped check" in names
    assert tests[0].assertions and "expect(tax(100)).toBe(18)" in tests[0].assertions[0].expression
    assert tests[1].is_skipped is True
    assert tests[1].skip_reason == "skip"


def test_treesitter_handles_describe_skip_and_snapshots() -> None:
    src = """
    describe.skip("Legacy", () => {
      test("matches snapshot", () => {
        expect(render()).toMatchSnapshot();
      });
    });
    """
    tests = discover_js_tests(
        src,
        repository_id="repo-1",
        commit_sha="def456",
        file_path="src/legacy.test.tsx",
    )
    assert len(tests) == 1
    assert tests[0].is_skipped is True
    assert tests[0].skip_reason == "suite.skip"
    assert len(tests[0].snapshot_refs) == 1


def test_treesitter_handles_node_test_assertions() -> None:
    src = """
    import test from "node:test";
    import assert from "node:assert/strict";
    test("adds numbers", () => {
      assert.equal(2 + 2, 4);
    });
    """
    tests = discover_js_tests(
        src,
        repository_id="repo-1",
        commit_sha="ghi789",
        file_path="tests/math.test.mjs",
    )
    assert len(tests) == 1
    assert tests[0].framework == Framework.NODE_TEST
    assert tests[0].assertions[0].kind == "assert"
