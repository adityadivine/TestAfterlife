"""Coverage differential analysis comparing current suite and resurrected tests."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CoverageSnapshot(BaseModel):
    revision: str
    covered_lines: dict[str, list[int]] = Field(default_factory=dict)  # file_path -> line numbers


class CoverageDeltaReport(BaseModel):
    revision: str
    newly_covered_lines: dict[str, list[int]] = Field(default_factory=dict)
    total_newly_covered: int = 0
    note: str = (
        "Line coverage is supporting evidence only; zero newly covered lines does not imply "
        "a historical test lacks valuable assertions."
    )


def compare_coverage(
    current: CoverageSnapshot,
    resurrected: CoverageSnapshot,
) -> CoverageDeltaReport:
    """Compute lines covered by the resurrected test that are uncovered by the current suite."""
    if current.revision != resurrected.revision:
        raise ValueError(
            f"Cannot compare coverage across mismatched revisions: "
            f"{current.revision!r} vs {resurrected.revision!r}"
        )
    newly: dict[str, list[int]] = {}
    total = 0
    for path, res_lines in resurrected.covered_lines.items():
        cur_set = set(current.covered_lines.get(path, []))
        extra = sorted(set(res_lines) - cur_set)
        if extra:
            newly[path] = extra
            total += len(extra)
    return CoverageDeltaReport(
        revision=current.revision,
        newly_covered_lines=newly,
        total_newly_covered=total,
    )
