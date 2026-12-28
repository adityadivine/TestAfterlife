"""Bounded content-addressed artifact storage (CAS) with integrity verification."""

from __future__ import annotations

import hashlib
from pathlib import Path


class StorageQuotaError(RuntimeError):
    """Raised when a CAS write exceeds the configured byte quota."""


class ContentAddressedStore:
    def __init__(self, root: Path, *, max_item_bytes: int = 10_000_000) -> None:
        self.root = root.resolve()
        self.max_item_bytes = max_item_bytes
        self.root.mkdir(parents=True, exist_ok=True)

    def _path_for_hex(self, hex_digest: str) -> Path:
        if len(hex_digest) != 64 or not all(c in "0123456789abcdef" for c in hex_digest):
            raise ValueError(f"Invalid SHA-256 hex digest: {hex_digest!r}")
        return self.root / hex_digest[:2] / hex_digest

    def put(self, data: bytes) -> str:
        """Store bytes by SHA-256 digest (deduplicated) and return 'sha256:<hex>'."""
        if len(data) > self.max_item_bytes:
            raise StorageQuotaError(
                f"Artifact size {len(data)} exceeds max_item_bytes={self.max_item_bytes}."
            )
        hex_digest = hashlib.sha256(data).hexdigest()
        dest = self._path_for_hex(hex_digest)
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        return f"sha256:{hex_digest}"

    def get(self, digest: str) -> bytes | None:
        """Retrieve bytes and verify SHA-256 integrity on read."""
        hex_digest = digest.removeprefix("sha256:")
        path = self._path_for_hex(hex_digest)
        if not path.exists():
            return None
        data = path.read_bytes()
        actual = hashlib.sha256(data).hexdigest()
        if actual != hex_digest:
            raise ValueError(f"CAS integrity check failed for {digest}")
        return data
