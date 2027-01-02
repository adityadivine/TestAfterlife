"""Reproducible self-archaeology evaluation on TestAfterlife's own Git repository."""

from __future__ import annotations

import json
import time
from pathlib import Path

from testafterlife.discovery.js_adapter import PARSER_VERSION as JS_PARSER_VERSION
from testafterlife.discovery.js_adapter import discover_js_tests
from testafterlife.discovery.python_adapter import discover_python_tests
from testafterlife.history.service import traverse_history


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    t0 = time.perf_counter()
    history = traverse_history(repo_root, max_commits=40)

    py_tests = 0
    js_tests = 0
    py_files = 0
    js_files = 0

    for py_file in sorted((repo_root / "engine" / "tests").rglob("test_*.py")):
        py_files += 1
        src = py_file.read_text(encoding="utf-8")
        py_tests += len(
            discover_python_tests(
                src,
                repository_id="self-eval",
                commit_sha="HEAD",
                file_path=str(py_file.relative_to(repo_root)).replace("\\", "/"),
            )
        )

    for js_file in sorted((repo_root / "apps" / "web" / "src" / "tests").rglob("*.test.ts*")):
        js_files += 1
        src = js_file.read_text(encoding="utf-8")
        js_tests += len(
            discover_js_tests(
                src,
                repository_id="self-eval",
                commit_sha="HEAD",
                file_path=str(js_file.relative_to(repo_root)).replace("\\", "/"),
            )
        )

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    report = {
        "repository": "adityadivine/TestAfterlife",
        "dataset_type": "real_local_repository_self_evaluation",
        "scope": history.scope.value,
        "commits_scanned": len(history.commits),
        "truncated": history.truncated,
        "python_test_files": py_files,
        "python_tests_discovered": py_tests,
        "js_ts_test_files": js_files,
        "js_ts_tests_discovered": js_tests,
        "js_ts_parser": JS_PARSER_VERSION,
        "elapsed_ms": elapsed_ms,
        "limitations": history.limitations,
    }
    out_path = repo_root / "benchmarks" / "results-self-archaeology.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
