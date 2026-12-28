"""Structured JavaScript/TypeScript test discovery for Jest, Vitest, and node:test."""

from __future__ import annotations

import re

from testafterlife.contracts.enums import Framework
from testafterlife.contracts.models import (
    AssertionRecord,
    SourceRange,
    TestVersionRecord,
    sha256_digest,
)

PARSER_VERSION = "js-structured-v1"

_TEST_DECL_RE = re.compile(
    r"^\s*(?:(?P<fn>it|test)(?P<mod>\.(?:skip|todo|only|each))?)\s*\(\s*(?P<quote>['\"`])(?P<name>.*?)(?P=quote)",
    re.MULTILINE,
)
_EXPECT_RE = re.compile(
    r"expect\((?:[^()]|\([^()]*\))*\)\.[A-Za-z0-9_.]+\((?:[^()]|\([^()]*\))*\)"
)
_NODE_ASSERT_RE = re.compile(r"assert\.[A-Za-z0-9_]+\((?:[^()]|\([^()]*\))*\)")
_SNAPSHOT_RE = re.compile(r"toMatch(?:Inline)?Snapshot\(")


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


def _extract_block(source: str, start_idx: int) -> tuple[str, int]:
    """Extract balanced brace block starting from the first '{' after start_idx."""
    brace_start = source.find("{", start_idx)
    if brace_start == -1:
        end_line_idx = source.find("\n", start_idx)
        end_idx = len(source) if end_line_idx == -1 else end_line_idx
        return source[start_idx:end_idx], end_idx

    depth = 0
    in_str: str | None = None
    i = brace_start
    while i < len(source):
        ch = source[i]
        if in_str:
            if ch == "\\" and i + 1 < len(source):
                i += 2
                continue
            if ch == in_str:
                in_str = None
        else:
            if ch in {"'", '"', "`"}:
                in_str = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return source[start_idx : i + 1], i + 1
        i += 1
    return source[start_idx:], len(source)


def discover_js_tests(
    source: str,
    *,
    repository_id: str,
    commit_sha: str,
    file_path: str,
    commit_timestamp: str | None = None,
) -> list[TestVersionRecord]:
    """Discover Jest, Vitest, and node:test declarations from JS/TS source."""
    framework = _detect_js_framework(source)
    results: list[TestVersionRecord] = []

    for match in _TEST_DECL_RE.finditer(source):
        name = match.group("name").strip()
        modifier = match.group("mod") or ""
        start_idx = match.start()
        snippet, end_idx = _extract_block(source, start_idx)

        start_line = source.count("\n", 0, start_idx) + 1
        end_line = source.count("\n", 0, end_idx) + 1
        qualified_name = f"{file_path}::{name}"
        tv_id = sha256_digest(f"{repository_id}:{commit_sha}:{file_path}:{qualified_name}")[:23]

        assertions: list[AssertionRecord] = []
        a_idx = 0
        for pattern, kind in ((_EXPECT_RE, "expect"), (_NODE_ASSERT_RE, "assert")):
            for am in pattern.finditer(snippet):
                a_idx += 1
                expr = am.group(0)
                fp = sha256_digest(f"js:{kind}:{_normalize(expr)}")
                assertions.append(
                    AssertionRecord(
                        id=f"{tv_id}#a{a_idx}",
                        test_version_id=tv_id,
                        kind=kind,
                        expression=expr,
                        fingerprint=fp,
                        language="javascript",
                    )
                )

        snapshot_refs = (
            [f"{file_path}::{name}#snapshot"] if _SNAPSHOT_RE.search(snippet) else []
        )
        normalized = _normalize(re.sub(r"(['\"`]).*?\1", "<STR>", snippet, count=1))
        results.append(
            TestVersionRecord(
                id=tv_id,
                repository_id=repository_id,
                commit_sha=commit_sha,
                commit_timestamp=commit_timestamp,
                file_path=file_path,
                framework=framework,
                qualified_name=qualified_name,
                source_range=SourceRange(start_line=start_line, end_line=max(start_line, end_line)),
                source_digest=sha256_digest(snippet),
                normalized_digest=sha256_digest(normalized),
                assertion_fingerprints=[a.fingerprint for a in assertions],
                assertions=assertions,
                parameterized=(modifier == ".each"),
                is_skipped=modifier in {".skip", ".todo"},
                skip_reason=modifier.lstrip(".") if modifier in {".skip", ".todo"} else None,
                snapshot_refs=snapshot_refs,
                source_snippet=snippet,
                provenance=PARSER_VERSION,
            )
        )
    return results
