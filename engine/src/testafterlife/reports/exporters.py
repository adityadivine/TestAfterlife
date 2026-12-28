"""Safe report and restoration patch exporters (XSS and CSV formula-injection safe)."""

from __future__ import annotations

import csv
import difflib
import html
import io
from collections.abc import Sequence

from testafterlife.recommendations.engine import RestorationRecommendation

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value: str) -> str:
    """Neutralize spreadsheet formula injection by prefixing risky cells with a single quote."""
    if value and value.startswith(_FORMULA_PREFIXES):
        return f"'{value}"
    return value


def export_restoration_patch(
    *,
    file_path: str,
    source_revision: str,
    target_revision: str,
    test_source: str,
    license_note: str = "Retains original source repository license.",
) -> str:
    """Generate a unified diff proposal with provenance headers. Never auto-applies."""
    diff = "".join(
        difflib.unified_diff(
            [],
            test_source.splitlines(keepends=True),
            fromfile="/dev/null",
            tofile=f"b/{file_path}",
        )
    )
    header = (
        f"# TestAfterlife Proposed Restoration Patch (DO NOT AUTO-APPLY)\n"
        f"# Source revision: {source_revision}\n"
        f"# Target revision: {target_revision}\n"
        f"# License: {license_note}\n"
    )
    return f"{header}{diff}"


def export_recommendations_csv(items: Sequence[RestorationRecommendation]) -> str:
    """Export recommendations to formula-injection-safe CSV."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["lineage_id", "test_name", "classification", "positive_signals", "negative_signals"]
    )
    for item in items:
        writer.writerow(
            [
                sanitize_csv_cell(item.lineage_id),
                sanitize_csv_cell(item.test_name),
                sanitize_csv_cell(item.classification.value),
                sanitize_csv_cell("; ".join(item.positive_signals)),
                sanitize_csv_cell("; ".join(item.negative_signals)),
            ]
        )
    return buf.getvalue()


def export_recommendations_html(
    title: str,
    items: Sequence[RestorationRecommendation],
) -> str:
    """Export recommendations to a safe self-contained HTML report with strict CSP."""
    safe_title = html.escape(title)
    rows_html: list[str] = []
    for item in items:
        rows_html.append(
            "<tr>"
            f"<td>{html.escape(item.test_name)}</td>"
            f"<td>{html.escape(item.classification.value)}</td>"
            f"<td>{html.escape(', '.join(item.positive_signals))}</td>"
            f"<td>{html.escape(', '.join(item.negative_signals))}</td>"
            "</tr>"
        )
    body_rows = "\n".join(rows_html)
    return (
        "<!doctype html>\n"
        '<html lang="en"><head><meta charset="utf-8">'
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; "
        "style-src 'unsafe-inline';\">"
        f"<title>{safe_title}</title>"
        "<style>body{font-family:system-ui,sans-serif;margin:2rem;}"
        "table{border-collapse:collapse;width:100%;}th,td{border:1px solid #d1d5db;"
        "padding:.5rem;text-align:left;}</style></head><body>"
        f"<h1>{safe_title}</h1>"
        "<table><thead><tr><th>Test</th><th>Recommendation</th>"
        "<th>Positive Signals</th><th>Negative Signals</th></tr></thead>"
        f"<tbody>{body_rows}</tbody></table></body></html>"
    )
