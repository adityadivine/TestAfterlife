"""Unit tests for hybrid RAG (FTS5 + vector + RRF), secret redaction, and historical cutoffs."""

from __future__ import annotations

from pathlib import Path

from testafterlife.ai.retrieval.hybrid_index import HybridEvidenceIndex


def test_secret_exclusion_redaction_and_reopen(tmp_path: Path) -> None:
    db = tmp_path / "rag.sqlite"
    idx = HybridEvidenceIndex(db)

    # .env files are skipped entirely.
    assert (
        idx.index_document(
            evidence_id="ev-env",
            repository_id="r1",
            evidence_type="doc",
            source_path=".env.local",
            text="SECRET=123",
            source_timestamp="2024-01-01T00:00:00Z",
        )
        is None
    )

    # Inline secrets are redacted.
    chunk = idx.index_document(
        evidence_id="ev-key",
        repository_id="r1",
        evidence_type="commit",
        source_path="docs/note.md",
        text="Token leaked: sk-1234567890abcdefghijklmnop in old test",
        source_timestamp="2024-01-01T00:00:00Z",
    )
    assert chunk is not None
    assert chunk.redacted is True
    assert "[REDACTED_SECRET]" in chunk.content
    assert "sk-1234567890" not in chunk.content
    idx.close()

    # Reopen persisted index.
    reopened = HybridEvidenceIndex(db)
    hits = reopened.search("old test", repository_id="r1")
    assert len(hits) == 1
    assert hits[0].chunk.evidence_id == "ev-key"
    reopened.close()


def test_historical_cutoff_prevents_future_leakage(tmp_path: Path) -> None:
    idx = HybridEvidenceIndex(tmp_path / "cutoff.sqlite")
    idx.index_document(
        evidence_id="ev-2022",
        repository_id="r1",
        evidence_type="test_source",
        source_path="tests/test_auth.py",
        text="session expiration returns 401 unauthorized",
        source_timestamp="2022-05-01T00:00:00Z",
    )
    idx.index_document(
        evidence_id="ev-2026-exp",
        repository_id="r1",
        evidence_type="experiment_result",
        source_path="experiments/run-99.json",
        text="session expiration resurrection failed in 2026",
        source_timestamp="2026-12-01T00:00:00Z",
    )

    # Query restricted to 2023 must NOT return the 2026 observation.
    hits = idx.search(
        "session expiration",
        repository_id="r1",
        historical_cutoff="2023-01-01T00:00:00Z",
        exclude_present_day_experiments=True,
    )
    assert [h.chunk.evidence_id for h in hits] == ["ev-2022"]
    assert idx.delete_evidence("ev-2022") == 1
    remaining = idx.search("session expiration", repository_id="r1")
    assert "ev-2022" not in [h.chunk.evidence_id for h in remaining]
    idx.close()
