"""Hybrid evidence retrieval (SQLite FTS5 + vector cosine + RRF) with historical cutoffs."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from pydantic import BaseModel, Field

from testafterlife.ai.models.embeddings import (
    DeterministicHashEmbedder,
    EmbeddingProvider,
    cosine_similarity,
)
from testafterlife.contracts.models import sha256_digest

_EXCLUDED_PATH_RE = re.compile(
    r"(?:^|/)(?:\.env(?:\..*)?|id_rsa|id_ed25519|.*\.(?:pem|key|pfx|p12))$",
    re.I,
)
_SECRET_RE = re.compile(
    r"(?:ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]+ PRIVATE KEY-----)"
)


class EvidenceChunk(BaseModel):
    chunk_id: str
    evidence_id: str
    repository_id: str
    evidence_type: str
    source_path: str
    content: str
    source_timestamp: str | None = None
    observation_timestamp: str | None = None
    revision: str | None = None
    content_digest: str
    redacted: bool = False


class RetrievalHit(BaseModel):
    chunk: EvidenceChunk
    rrf_score: float
    matched_by: list[str] = Field(default_factory=list)


def is_sensitive_path(path: str) -> bool:
    return bool(_EXCLUDED_PATH_RE.search(path.replace("\\", "/")))


def redact_secrets(text: str) -> tuple[str, bool]:
    redacted = _SECRET_RE.sub("[REDACTED_SECRET]", text)
    return redacted, (redacted != text)


class HybridEvidenceIndex:
    """Persistent SQLite FTS5 + vector index with Reciprocal Rank Fusion and historical cutoffs."""

    def __init__(
        self,
        db_path: Path | str,
        *,
        embedder: EmbeddingProvider | None = None,
    ) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.embedder: EmbeddingProvider = embedder or DeterministicHashEmbedder()
        self._conn = sqlite3.connect(str(self.db_path))
        self._init_schema()

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS evidence_chunks (
                    chunk_id TEXT PRIMARY KEY,
                    evidence_id TEXT NOT NULL,
                    repository_id TEXT NOT NULL,
                    evidence_type TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source_timestamp TEXT,
                    observation_timestamp TEXT,
                    revision TEXT,
                    content_digest TEXT NOT NULL,
                    redacted INTEGER NOT NULL DEFAULT 0,
                    embedding_json TEXT NOT NULL,
                    embedder_id TEXT NOT NULL
                );
                """
            )
            self._conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
                    chunk_id UNINDEXED,
                    content
                );
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS index_metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                """
            )
            existing_embedder = self._conn.execute(
                "SELECT value FROM index_metadata WHERE key = 'embedder_id';"
            ).fetchone()
            if existing_embedder is not None and existing_embedder[0] != self.embedder.model_id:
                raise ValueError(
                    f"Stale index: built with embedder {existing_embedder[0]!r}, "
                    f"cannot reopen with {self.embedder.model_id!r}."
                )
            self._conn.execute(
                "INSERT OR REPLACE INTO index_metadata (key, value) VALUES ('embedder_id', ?);",
                (self.embedder.model_id,),
            )
            self._conn.execute(
                "INSERT OR REPLACE INTO index_metadata (key, value) VALUES ('dimension', ?);",
                (str(self.embedder.dimension),),
            )

    def delete_evidence(self, evidence_id: str) -> int:
        """Delete all indexed chunks for an evidence_id from both metadata and FTS5 tables."""
        with self._conn:
            rows = self._conn.execute(
                "SELECT chunk_id FROM evidence_chunks WHERE evidence_id = ?;", (evidence_id,)
            ).fetchall()
            chunk_ids = [r[0] for r in rows]
            if not chunk_ids:
                return 0
            for cid in chunk_ids:
                self._conn.execute("DELETE FROM chunks_fts WHERE chunk_id = ?;", (cid,))
            self._conn.execute(
                "DELETE FROM evidence_chunks WHERE evidence_id = ?;", (evidence_id,)
            )
            return len(chunk_ids)

    def close(self) -> None:
        self._conn.close()

    def index_document(
        self,
        *,
        evidence_id: str,
        repository_id: str,
        evidence_type: str,
        source_path: str,
        text: str,
        source_timestamp: str | None = None,
        observation_timestamp: str | None = None,
        revision: str | None = None,
        max_bytes: int = 200_000,
    ) -> EvidenceChunk | None:
        """Ingest a document into FTS5 + vector store; skips sensitive files and redacts secrets."""
        if is_sensitive_path(source_path):
            return None
        if len(text.encode("utf-8")) > max_bytes:
            raise ValueError(f"Document exceeds max_bytes={max_bytes}")

        cleaned, was_redacted = redact_secrets(text)
        digest = sha256_digest(cleaned)
        chunk_id = sha256_digest(f"{repository_id}:{evidence_id}:{digest}")[:23]
        vec = self.embedder.embed(cleaned)

        with self._conn:
            existing = self._conn.execute(
                "SELECT chunk_id FROM evidence_chunks WHERE chunk_id = ?;", (chunk_id,)
            ).fetchone()
            if existing is None:
                self._conn.execute(
                    """
                    INSERT INTO evidence_chunks (
                        chunk_id, evidence_id, repository_id, evidence_type, source_path,
                        content, source_timestamp, observation_timestamp, revision,
                        content_digest, redacted, embedding_json, embedder_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        chunk_id,
                        evidence_id,
                        repository_id,
                        evidence_type,
                        source_path,
                        cleaned,
                        source_timestamp,
                        observation_timestamp,
                        revision,
                        digest,
                        1 if was_redacted else 0,
                        json.dumps(vec),
                        self.embedder.model_id,
                    ),
                )
                self._conn.execute(
                    "INSERT INTO chunks_fts (chunk_id, content) VALUES (?, ?);",
                    (chunk_id, cleaned),
                )

        return EvidenceChunk(
            chunk_id=chunk_id,
            evidence_id=evidence_id,
            repository_id=repository_id,
            evidence_type=evidence_type,
            source_path=source_path,
            content=cleaned,
            source_timestamp=source_timestamp,
            observation_timestamp=observation_timestamp,
            revision=revision,
            content_digest=digest,
            redacted=was_redacted,
        )

    def search(
        self,
        query: str,
        *,
        repository_id: str | None = None,
        historical_cutoff: str | None = None,
        exclude_present_day_experiments: bool = False,
        top_k: int = 5,
        rrf_k: int = 60,
    ) -> list[RetrievalHit]:
        """Run hybrid FTS5 + vector search fused with RRF and strict historical cutoffs."""
        rows = self._conn.execute(
            """
            SELECT chunk_id, evidence_id, repository_id, evidence_type, source_path,
                   content, source_timestamp, observation_timestamp, revision,
                   content_digest, redacted, embedding_json
            FROM evidence_chunks
            """
        ).fetchall()

        eligible: dict[str, tuple[EvidenceChunk, list[float]]] = {}
        for row in rows:
            repo = row[2]
            src_ts = row[6]
            ev_type = row[3]
            if repository_id and repo != repository_id:
                continue
            if historical_cutoff and (src_ts is None or src_ts > historical_cutoff):
                continue
            if exclude_present_day_experiments and ev_type == "experiment_result":
                continue
            chunk = EvidenceChunk(
                chunk_id=row[0],
                evidence_id=row[1],
                repository_id=repo,
                evidence_type=ev_type,
                source_path=row[4],
                content=row[5],
                source_timestamp=src_ts,
                observation_timestamp=row[7],
                revision=row[8],
                content_digest=row[9],
                redacted=bool(row[10]),
            )
            eligible[chunk.chunk_id] = (chunk, json.loads(row[11]))

        if not eligible:
            return []

        # 1. Keyword ranking via SQLite FTS5.
        fts_tokens = [tok for tok in re.findall(r"[A-Za-z0-9_]+", query) if tok]
        fts_ranks: dict[str, int] = {}
        if fts_tokens:
            fts_query = " OR ".join(f'"{t}"' for t in fts_tokens)
            fts_rows = self._conn.execute(
                "SELECT chunk_id FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY rank LIMIT 50;",
                (fts_query,),
            ).fetchall()
            rank_idx = 1
            for (cid,) in fts_rows:
                if cid in eligible:
                    fts_ranks[cid] = rank_idx
                    rank_idx += 1

        # 2. Vector similarity ranking.
        q_vec = self.embedder.embed(query)
        vec_scored = sorted(
            ((cid, cosine_similarity(q_vec, vec)) for cid, (_, vec) in eligible.items()),
            key=lambda x: x[1],
            reverse=True,
        )
        vec_ranks = {cid: i + 1 for i, (cid, score) in enumerate(vec_scored[:50]) if score > 0}

        # 3. Reciprocal Rank Fusion.
        all_ids = set(fts_ranks) | set(vec_ranks)
        hits: list[RetrievalHit] = []
        for cid in all_ids:
            score = 0.0
            matched: list[str] = []
            if cid in fts_ranks:
                score += 1.0 / (rrf_k + fts_ranks[cid])
                matched.append("fts5")
            if cid in vec_ranks:
                score += 1.0 / (rrf_k + vec_ranks[cid])
                matched.append("vector")
            hits.append(RetrievalHit(chunk=eligible[cid][0], rrf_score=score, matched_by=matched))

        hits.sort(key=lambda h: h.rrf_score, reverse=True)
        return hits[:top_k]
