"""Unit tests for SQLite persistence, migrations, CAS integrity, and safe bundle import."""

from __future__ import annotations

from pathlib import Path

import pytest

from testafterlife.contracts.enums import EpistemicClass
from testafterlife.contracts.models import (
    EvidenceItem,
    InvestigationBundle,
    RepositoryRecord,
)
from testafterlife.storage.cas import ContentAddressedStore, StorageQuotaError
from testafterlife.storage.sqlite_store import SQLiteStore, import_investigation_json


def test_cas_deduplication_quota_and_tamper_detection(tmp_path: Path) -> None:
    cas = ContentAddressedStore(tmp_path / "cas", max_item_bytes=100)
    d1 = cas.put(b"historical test bytes")
    d2 = cas.put(b"historical test bytes")
    assert d1 == d2
    assert cas.get(d1) == b"historical test bytes"

    with pytest.raises(StorageQuotaError):
        cas.put(b"x" * 200)

    # Corrupt file on disk -> integrity check must fail.
    hex_d = d1.removeprefix("sha256:")
    corrupt_path = tmp_path / "cas" / hex_d[:2] / hex_d
    corrupt_path.write_bytes(b"tampered")
    with pytest.raises(ValueError, match="integrity check failed"):
        cas.get(d1)


def test_sqlite_roundtrip_and_import_validation(tmp_path: Path) -> None:
    store = SQLiteStore(tmp_path / "testafterlife.sqlite")
    repo = RepositoryRecord(
        id="repo-1",
        name="demo",
        source_type="synthetic",
        location="fixtures/demo",
        is_synthetic=True,
    )
    ev = EvidenceItem(
        id="ev-1",
        evidence_type="commit",
        source="git",
        content_digest="sha256:" + "0" * 64,
        epistemic_class=EpistemicClass.OBSERVED,
        summary="Test deletion commit",
    )
    bundle = InvestigationBundle(
        id="inv-1",
        title="Demo Investigation",
        is_synthetic=True,
        repository=repo,
        evidence=[ev],
    )
    store.save_investigation(bundle)

    loaded = store.get_investigation("inv-1")
    assert loaded is not None
    assert loaded.title == "Demo Investigation"
    assert store.get_evidence("ev-1") is not None

    reimported = import_investigation_json(bundle.model_dump_json())
    assert reimported.id == "inv-1"

    with pytest.raises(ValueError, match="schema_version"):
        import_investigation_json('{"schema_version": "v99"}')

    store.close()
