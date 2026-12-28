"""Syntax-aware Python test discovery for pytest and unittest."""

from __future__ import annotations

import ast
import re
from typing import Any

from testafterlife.contracts.enums import Framework
from testafterlife.contracts.models import (
    AssertionRecord,
    SourceRange,
    TestVersionRecord,
    sha256_digest,
)

PARSER_VERSION = "py-ast-v1"

_BUILTINS = {
    "True",
    "False",
    "None",
    "len",
    "str",
    "int",
    "float",
    "bool",
    "list",
    "dict",
    "set",
    "tuple",
    "range",
    "isinstance",
    "issubclass",
    "assert",
    "pytest",
    "self",
    "cls",
    "Exception",
    "ValueError",
    "TypeError",
    "KeyError",
    "RuntimeError",
}


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _detect_python_framework(tree: ast.Module) -> Framework:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "pytest":
                    return Framework.PYTEST
                if alias.name == "unittest":
                    return Framework.UNITTEST
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module.startswith("pytest"):
                return Framework.PYTEST
            if node.module.startswith("unittest"):
                return Framework.UNITTEST
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for base in node.bases:
                if isinstance(base, ast.Attribute) and base.attr == "TestCase":
                    return Framework.UNITTEST
                if isinstance(base, ast.Name) and base.id == "TestCase":
                    return Framework.UNITTEST
    return Framework.PYTEST


def _extract_decorator_info(
    decorators: list[ast.expr],
) -> tuple[bool, str | None, bool, bool, int | None]:
    is_skipped = False
    skip_reason: str | None = None
    is_xfail = False
    parameterized = False
    parameter_count: int | None = None

    for dec in decorators:
        target = dec.func if isinstance(dec, ast.Call) else dec
        src = ast.unparse(target)
        if src.endswith(("mark.skip", "unittest.skip")):
            is_skipped = True
            if isinstance(dec, ast.Call):
                if dec.args and isinstance(dec.args[0], ast.Constant):
                    skip_reason = str(dec.args[0].value)
                else:
                    for kw in dec.keywords:
                        if kw.arg == "reason" and isinstance(kw.value, ast.Constant):
                            skip_reason = str(kw.value.value)
        elif src.endswith(("mark.skipif", "unittest.skipIf")):
            is_skipped = True
            if isinstance(dec, ast.Call):
                for kw in dec.keywords:
                    if kw.arg == "reason" and isinstance(kw.value, ast.Constant):
                        skip_reason = str(kw.value.value)
        elif src.endswith(("mark.xfail", "unittest.expectedFailure")):
            is_xfail = True
        elif src.endswith("mark.parametrize"):
            parameterized = True
            if isinstance(dec, ast.Call) and len(dec.args) >= 2:
                argvals = dec.args[1]
                if isinstance(argvals, (ast.List, ast.Tuple)):
                    parameter_count = len(argvals.elts)
    return is_skipped, skip_reason, is_xfail, parameterized, parameter_count


def _extract_assertions(
    func_node: ast.FunctionDef | ast.AsyncFunctionDef,
    test_version_id: str,
) -> list[AssertionRecord]:
    assertions: list[AssertionRecord] = []
    idx = 0
    for node in ast.walk(func_node):
        if isinstance(node, ast.Assert):
            idx += 1
            expr = ast.unparse(node.test)
            kind = "assert"
            op: str | None = None
            expected_repr: str | None = None
            if isinstance(node.test, ast.Compare) and len(node.test.ops) == 1:
                op = type(node.test.ops[0]).__name__
                kind = "compare"
                if node.test.comparators:
                    expected_repr = ast.unparse(node.test.comparators[0])
            fp = sha256_digest(f"py:{kind}:{op or ''}:{_normalize_whitespace(expr)}")
            assertions.append(
                AssertionRecord(
                    id=f"{test_version_id}#a{idx}",
                    test_version_id=test_version_id,
                    kind=kind,
                    operator=op,
                    expression=expr,
                    expected_repr=expected_repr,
                    fingerprint=fp,
                    source_range=SourceRange(
                        start_line=node.lineno,
                        end_line=node.end_lineno or node.lineno,
                    ),
                    language="python",
                )
            )
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr = node.func.attr
            if attr.startswith("assert") or attr == "raises":
                idx += 1
                expr = ast.unparse(node)
                expected_repr = ast.unparse(node.args[0]) if node.args else None
                kind = "raises" if attr == "raises" else attr
                fp = sha256_digest(f"py:{kind}:{_normalize_whitespace(expr)}")
                assertions.append(
                    AssertionRecord(
                        id=f"{test_version_id}#a{idx}",
                        test_version_id=test_version_id,
                        kind=kind,
                        operator=attr,
                        expression=expr,
                        expected_repr=expected_repr,
                        fingerprint=fp,
                        source_range=SourceRange(
                            start_line=node.lineno,
                            end_line=node.end_lineno or node.lineno,
                        ),
                        language="python",
                    )
                )
    return assertions


def _extract_referenced_symbols(func_node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    symbols: set[str] = set()
    for node in ast.walk(func_node):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id not in _BUILTINS:
                symbols.add(node.func.id)
            elif isinstance(node.func, ast.Attribute) and node.func.attr not in _BUILTINS:
                symbols.add(node.func.attr)
    return sorted(symbols)


def _has_dynamic_test_generation(tree: ast.Module) -> bool:
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "setattr"
            and any(
                isinstance(arg, ast.Constant) and str(arg.value).startswith("test_")
                for arg in node.args
            )
        ):
            return True
        if isinstance(node, ast.For):
            for child in ast.walk(node):
                if (
                    isinstance(child, ast.Subscript)
                    and isinstance(child.value, ast.Call)
                    and isinstance(child.value.func, ast.Name)
                    and child.value.func.id == "globals"
                ):
                    return True
    return False


def discover_python_tests(
    source: str,
    *,
    repository_id: str,
    commit_sha: str,
    file_path: str,
    commit_timestamp: str | None = None,
) -> list[TestVersionRecord]:
    """Parse Python source with ast and return discovered TestVersionRecord items."""
    try:
        tree = ast.parse(source, filename=file_path)
    except SyntaxError:
        return []

    framework = _detect_python_framework(tree)
    lines = source.splitlines()
    results: list[TestVersionRecord] = []

    def _build_record(
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        qualified_name: str,
        class_decorators: list[ast.expr] | None = None,
    ) -> TestVersionRecord:
        start = node.lineno
        end = node.end_lineno or node.lineno
        snippet = "\n".join(lines[start - 1 : end])
        all_decs = [*(class_decorators or []), *node.decorator_list]
        is_skipped, skip_reason, is_xfail, parameterized, param_count = _extract_decorator_info(
            all_decs
        )
        source_digest = sha256_digest(snippet)
        normalized_body = _normalize_whitespace(ast.unparse(node))
        # Normalize function name out of body digest so renames match cleanly.
        norm_without_name = re.sub(
            rf"\bdef\s+{re.escape(node.name)}\b",
            "def __TEST__",
            normalized_body,
            count=1,
        )
        normalized_digest = sha256_digest(norm_without_name)
        tv_id = sha256_digest(f"{repository_id}:{commit_sha}:{file_path}:{qualified_name}")[:23]
        assertions = _extract_assertions(node, tv_id)
        fixtures = [arg.arg for arg in node.args.args if arg.arg not in {"self", "cls"}]
        return TestVersionRecord(
            id=tv_id,
            repository_id=repository_id,
            commit_sha=commit_sha,
            commit_timestamp=commit_timestamp,
            file_path=file_path,
            framework=framework,
            qualified_name=qualified_name,
            source_range=SourceRange(start_line=start, end_line=end),
            source_digest=source_digest,
            normalized_digest=normalized_digest,
            assertion_fingerprints=[a.fingerprint for a in assertions],
            assertions=assertions,
            fixtures=fixtures,
            referenced_symbols=_extract_referenced_symbols(node),
            parameterized=parameterized,
            parameter_count=param_count,
            is_skipped=is_skipped,
            skip_reason=skip_reason,
            is_xfail=is_xfail,
            source_snippet=snippet,
            provenance=PARSER_VERSION,
        )

    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)) and stmt.name.startswith(
            "test_"
        ):
            results.append(_build_record(stmt, f"{file_path}::{stmt.name}"))
        elif isinstance(stmt, ast.ClassDef) and (
            stmt.name.startswith("Test")
            or any(
                (isinstance(b, ast.Attribute) and b.attr == "TestCase")
                or (isinstance(b, ast.Name) and b.id == "TestCase")
                for b in stmt.bases
            )
        ):
            for member in stmt.body:
                if isinstance(
                    member, (ast.FunctionDef, ast.AsyncFunctionDef)
                ) and member.name.startswith("test_"):
                    results.append(
                        _build_record(
                            member,
                            f"{file_path}::{stmt.name}::{member.name}",
                            class_decorators=stmt.decorator_list,
                        )
                    )

    if _has_dynamic_test_generation(tree):
        tv_id = sha256_digest(f"{repository_id}:{commit_sha}:{file_path}::__dynamic__")[:23]
        results.append(
            TestVersionRecord(
                id=tv_id,
                repository_id=repository_id,
                commit_sha=commit_sha,
                commit_timestamp=commit_timestamp,
                file_path=file_path,
                framework=framework,
                qualified_name=f"{file_path}::__dynamic_unresolved__",
                source_range=SourceRange(start_line=1, end_line=max(1, len(lines))),
                source_digest=sha256_digest(source),
                normalized_digest=sha256_digest(source),
                dynamic_unresolved=True,
                provenance=PARSER_VERSION,
            )
        )

    return results


def parse_capabilities() -> dict[str, Any]:
    return {
        "frameworks": [Framework.PYTEST.value, Framework.UNITTEST.value],
        "parser_version": PARSER_VERSION,
        "supported_syntax": [
            "top-level test_* functions",
            "class-based tests (Test* and unittest.TestCase)",
            "async tests",
            "pytest.mark.parametrize",
            "skip / skipif / xfail / expectedFailure",
            "assert statements and self.assert* / pytest.raises calls",
        ],
        "limitations": [
            "Dynamic test generation via setattr/globals() is flagged as dynamic_unresolved.",
            "Conftest fixtures declared in other files are recorded by name only.",
        ],
    }
