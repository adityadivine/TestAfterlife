"""Unified test discovery service with content-digest caching."""

from __future__ import annotations

from testafterlife.contracts.models import TestVersionRecord, sha256_digest
from testafterlife.discovery.js_adapter import (
    PARSER_VERSION as JS_PARSER_VERSION,
)
from testafterlife.discovery.js_adapter import (
    discover_js_tests,
)
from testafterlife.discovery.python_adapter import (
    PARSER_VERSION as PY_PARSER_VERSION,
)
from testafterlife.discovery.python_adapter import (
    discover_python_tests,
)

PY_SUFFIXES = (".py",)
JS_SUFFIXES = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts")


class DiscoveryCache:
    """In-memory cache keyed by (content_digest, parser_version, file_path)."""

    def __init__(self) -> None:
        self._store: dict[tuple[str, str, str], list[TestVersionRecord]] = {}

    def get(self, key: tuple[str, str, str]) -> list[TestVersionRecord] | None:
        return self._store.get(key)

    def put(self, key: tuple[str, str, str], value: list[TestVersionRecord]) -> None:
        self._store[key] = value


def is_candidate_test_file(file_path: str) -> bool:
    lower = file_path.lower().replace("\\", "/")
    name = lower.rsplit("/", 1)[-1]
    if lower.endswith(PY_SUFFIXES):
        return name.startswith("test_") or name.endswith("_test.py") or "/tests/" in f"/{lower}"
    if lower.endswith(JS_SUFFIXES):
        return (
            ".test." in name
            or ".spec." in name
            or "/__tests__/" in f"/{lower}"
            or "/tests/" in f"/{lower}"
        )
    return False


def discover_tests_in_source(
    source: str,
    *,
    repository_id: str,
    commit_sha: str,
    file_path: str,
    commit_timestamp: str | None = None,
    cache: DiscoveryCache | None = None,
) -> list[TestVersionRecord]:
    """Discover tests in a single historical file snapshot."""
    digest = sha256_digest(source)
    if file_path.endswith(PY_SUFFIXES):
        parser_ver = PY_PARSER_VERSION
        cache_key = (digest, parser_ver, file_path)
        if cache is not None and (hit := cache.get(cache_key)) is not None:
            return hit
        found = discover_python_tests(
            source,
            repository_id=repository_id,
            commit_sha=commit_sha,
            file_path=file_path,
            commit_timestamp=commit_timestamp,
        )
    elif file_path.endswith(JS_SUFFIXES):
        parser_ver = JS_PARSER_VERSION
        cache_key = (digest, parser_ver, file_path)
        if cache is not None and (hit := cache.get(cache_key)) is not None:
            return hit
        found = discover_js_tests(
            source,
            repository_id=repository_id,
            commit_sha=commit_sha,
            file_path=file_path,
            commit_timestamp=commit_timestamp,
        )
    else:
        return []

    if cache is not None:
        cache.put(cache_key, found)
    return found
