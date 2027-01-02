"""Tree-sitter AST-based JavaScript/TypeScript test discovery for Jest, Vitest, and node:test."""

from __future__ import annotations

import re

import tree_sitter_javascript as tsjs
import tree_sitter_typescript as tsts
from tree_sitter import Language, Node, Parser

from testafterlife.contracts.enums import Framework
from testafterlife.contracts.models import (
    AssertionRecord,
    SourceRange,
    TestVersionRecord,
    sha256_digest,
)

PARSER_VERSION = "js-treesitter-v2"

_JS_LANG = Language(tsjs.language())
_TS_LANG = Language(tsts.language_typescript())
_TSX_LANG = Language(tsts.language_tsx())

_TEST_CALLEES = {"it", "test"}
_SUITE_CALLEES = {"describe", "suite"}
_MODIFIERS = {"skip", "todo", "only", "each"}
_SNAPSHOT_METHODS = {"toMatchSnapshot", "toMatchInlineSnapshot"}


def _parser_for_path(file_path: str) -> Parser:
    lower = file_path.lower()
    if lower.endswith(".tsx"):
        return Parser(_TSX_LANG)
    if lower.endswith((".ts", ".mts", ".cts")):
        return Parser(_TS_LANG)
    return Parser(_JS_LANG)


def _detect_js_framework(source: str) -> Framework:
    if re.search(r"from\s+['\"]vitest['\"]|require\(['\"]vitest['\"]\)", source):
        return Framework.VITEST
    if re.search(r"from\s+['\"]node:test['\"]|require\(['\"]node:test['\"]\)", source):
        return Framework.NODE_TEST
    if re.search(r"from\s+['\"]@jest/|jest\.", source):
        return Framework.JEST
    if "expect(" in source:
        return Framework.JEST
    return Framework.UNKNOWN


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _node_text(source_bytes: bytes, node: Node) -> str:
    return source_bytes[node.start_byte : node.end_byte].decode("utf-8", errors="replace")


def _unquote(raw: str) -> str:
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in {"'", '"', "`"}:
        return raw[1:-1].strip()
    return raw.strip()


def _callee_parts(source_bytes: bytes, fn_node: Node | None) -> tuple[str, str]:
    """Return (base_name, modifier) for identifier or member_expression callee."""
    if fn_node is None:
        return "", ""
    if fn_node.type == "identifier":
        return _node_text(source_bytes, fn_node), ""
    if fn_node.type == "member_expression":
        obj = fn_node.child_by_field_name("object")
        prop = fn_node.child_by_field_name("property")
        if obj is not None and prop is not None:
            if obj.type == "identifier":
                return _node_text(source_bytes, obj), _node_text(source_bytes, prop)
            if obj.type == "member_expression":
                base, _ = _callee_parts(source_bytes, obj)
                return base, _node_text(source_bytes, prop)
    return "", ""


def _first_string_arg(source_bytes: bytes, args_node: Node | None) -> str | None:
    if args_node is None:
        return None
    for child in args_node.named_children:
        if child.type in {"string", "template_string"}:
            return _unquote(_node_text(source_bytes, child))
        break
    return None


def _collect_assertions(
    source_bytes: bytes,
    root: Node,
    tv_id: str,
) -> tuple[list[AssertionRecord], bool]:
    assertions: list[AssertionRecord] = []
    has_snapshot = False
    stack = [root]
    while stack:
        node = stack.pop()
        if node.type == "call_expression":
            fn = node.child_by_field_name("function")
            if fn is not None and fn.type == "member_expression":
                prop = fn.child_by_field_name("property")
                prop_name = _node_text(source_bytes, prop) if prop is not None else ""
                if prop_name in _SNAPSHOT_METHODS:
                    has_snapshot = True
                obj = fn.child_by_field_name("object")
                obj_text = _node_text(source_bytes, obj) if obj is not None else ""
                if obj_text.startswith("expect("):
                    expr = _node_text(source_bytes, node)
                    fp = sha256_digest(f"js:expect:{_normalize(expr)}")
                    assertions.append(
                        AssertionRecord(
                            id=f"{tv_id}#a{len(assertions) + 1}",
                            test_version_id=tv_id,
                            kind="expect",
                            expression=expr,
                            fingerprint=fp,
                            language="javascript",
                        )
                    )
                elif obj_text == "assert":
                    expr = _node_text(source_bytes, node)
                    fp = sha256_digest(f"js:assert:{_normalize(expr)}")
                    assertions.append(
                        AssertionRecord(
                            id=f"{tv_id}#a{len(assertions) + 1}",
                            test_version_id=tv_id,
                            kind="assert",
                            expression=expr,
                            fingerprint=fp,
                            language="javascript",
                        )
                    )
        stack.extend(reversed(node.named_children))
    return assertions, has_snapshot


def _walk(
    node: Node,
    source_bytes: bytes,
    *,
    repository_id: str,
    commit_sha: str,
    file_path: str,
    commit_timestamp: str | None,
    framework: Framework,
    suite_stack: list[str],
    suite_skipped: bool,
    results: list[TestVersionRecord],
) -> None:
    if node.type == "call_expression":
        fn = node.child_by_field_name("function")
        args = node.child_by_field_name("arguments")
        base, mod = _callee_parts(source_bytes, fn)
        if base in _SUITE_CALLEES and (mod == "" or mod in _MODIFIERS):
            suite_name = _first_string_arg(source_bytes, args)
            if suite_name:
                next_stack = [*suite_stack, suite_name]
                next_skipped = suite_skipped or (mod == "skip")
                if args is not None:
                    for child in args.named_children:
                        _walk(
                            child,
                            source_bytes,
                            repository_id=repository_id,
                            commit_sha=commit_sha,
                            file_path=file_path,
                            commit_timestamp=commit_timestamp,
                            framework=framework,
                            suite_stack=next_stack,
                            suite_skipped=next_skipped,
                            results=results,
                        )
                return
        if base in _TEST_CALLEES and (mod == "" or mod in _MODIFIERS):
            name = _first_string_arg(source_bytes, args)
            if name:
                full_name = " > ".join([*suite_stack, name]) if suite_stack else name
                snippet = _node_text(source_bytes, node)
                start_line = node.start_point[0] + 1
                end_line = max(start_line, node.end_point[0] + 1)
                qualified_name = f"{file_path}::{full_name}"
                tv_id = sha256_digest(
                    f"{repository_id}:{commit_sha}:{file_path}:{qualified_name}"
                )[:23]
                assertions, has_snapshot = _collect_assertions(source_bytes, node, tv_id)
                snapshot_refs = [f"{qualified_name}#snapshot"] if has_snapshot else []
                normalized = _normalize(re.sub(r"(['\"`]).*?\1", "<STR>", snippet, count=1))
                is_skipped = suite_skipped or mod in {"skip", "todo"}
                skip_reason = (
                    mod
                    if mod in {"skip", "todo"}
                    else ("suite.skip" if suite_skipped else None)
                )
                results.append(
                    TestVersionRecord(
                        id=tv_id,
                        repository_id=repository_id,
                        commit_sha=commit_sha,
                        commit_timestamp=commit_timestamp,
                        file_path=file_path,
                        framework=framework,
                        qualified_name=qualified_name,
                        source_range=SourceRange(start_line=start_line, end_line=end_line),
                        source_digest=sha256_digest(snippet),
                        normalized_digest=sha256_digest(normalized),
                        assertion_fingerprints=[a.fingerprint for a in assertions],
                        assertions=assertions,
                        parameterized=(mod == "each"),
                        is_skipped=is_skipped,
                        skip_reason=skip_reason,
                        snapshot_refs=snapshot_refs,
                        source_snippet=snippet,
                        provenance=PARSER_VERSION,
                    )
                )
                return

    for child in node.named_children:
        _walk(
            child,
            source_bytes,
            repository_id=repository_id,
            commit_sha=commit_sha,
            file_path=file_path,
            commit_timestamp=commit_timestamp,
            framework=framework,
            suite_stack=suite_stack,
            suite_skipped=suite_skipped,
            results=results,
        )


def discover_js_tests(
    source: str,
    *,
    repository_id: str,
    commit_sha: str,
    file_path: str,
    commit_timestamp: str | None = None,
) -> list[TestVersionRecord]:
    """Discover Jest, Vitest, and node:test declarations from JS/TS source using Tree-sitter."""
    framework = _detect_js_framework(source)
    parser = _parser_for_path(file_path)
    source_bytes = source.encode("utf-8")
    tree = parser.parse(source_bytes)
    results: list[TestVersionRecord] = []
    _walk(
        tree.root_node,
        source_bytes,
        repository_id=repository_id,
        commit_sha=commit_sha,
        file_path=file_path,
        commit_timestamp=commit_timestamp,
        framework=framework,
        suite_stack=[],
        suite_skipped=False,
        results=results,
    )
    return results
