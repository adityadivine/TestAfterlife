"""SQLite persistence layer with schema migrations and transactional writes."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from testafterlife.contracts.models import (
    SCHEMA_VERSION,
    EvidenceItem,
    ExperimentApproval,
    ExperimentPlan,
    ExperimentResult,
    InvestigationBundle,
    RepositoryRecord,
)

_MIGRATIONS: list[tuple[int, str]] = [
    (
        1,
        """
        CREATE TABLE IF NOT EXISTS repositories (
            id TEXT PRIMARY KEY,
            payload TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS investigations (
            id TEXT PRIMARY KEY,
            repository_id TEXT NOT NULL,
            title TEXT NOT NULL,
            payload TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (repository_id) REFERENCES repositories(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS experiment_plans (
            id TEXT PRIMARY KEY,
            repository_id TEXT NOT NULL,
            plan_digest TEXT NOT NULL,
            payload TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS experiment_approvals (
            plan_id TEXT PRIMARY KEY,
            plan_digest TEXT NOT NULL,
            approved_by TEXT NOT NULL,
            approved_at TEXT NOT NULL,
            payload TEXT NOT NULL,
            FOREIGN KEY (plan_id) REFERENCES experiment_plans(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS experiment_results (
            id TEXT PRIMARY KEY,
            plan_id TEXT NOT NULL,
            status TEXT NOT NULL,
            payload TEXT NOT NULL,
            FOREIGN KEY (plan_id) REFERENCES experiment_plans(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS evidence (
            id TEXT PRIMARY KEY,
            content_digest TEXT NOT NULL,
            epistemic_class TEXT NOT NULL,
            payload TEXT NOT NULL
        );
        """,
    )
]


class SQLiteStore:
    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.execute("PRAGMA foreign_keys = ON;")
        self._conn.execute("PRAGMA journal_mode = WAL;")
        self._migrate()

    def _migrate(self) -> None:
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY);"
        )
        applied = {
            row[0]
            for row in self._conn.execute("SELECT version FROM schema_migrations;").fetchall()
        }
        for version, sql in _MIGRATIONS:
            if version not in applied:
                with self._conn:
                    self._conn.executescript(sql)
                    self._conn.execute(
                        "INSERT INTO schema_migrations (version) VALUES (?);", (version,)
                    )

    def close(self) -> None:
        self._conn.close()

    def save_repository(self, repo: RepositoryRecord) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO repositories (id, payload, created_at) VALUES (?, ?, ?);",
                (repo.id, repo.model_dump_json(), repo.created_at),
            )

    def get_repository(self, repo_id: str) -> RepositoryRecord | None:
        row = self._conn.execute(
            "SELECT payload FROM repositories WHERE id = ?;", (repo_id,)
        ).fetchone()
        return RepositoryRecord.model_validate_json(row[0]) if row else None

    def list_repositories(self) -> list[RepositoryRecord]:
        rows = self._conn.execute(
            "SELECT payload FROM repositories ORDER BY created_at DESC;"
        ).fetchall()
        return [RepositoryRecord.model_validate_json(r[0]) for r in rows]

    def save_investigation(self, bundle: InvestigationBundle) -> None:
        self.save_repository(bundle.repository)
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO investigations "
                "(id, repository_id, title, payload, created_at) VALUES (?, ?, ?, ?, ?);",
                (
                    bundle.id,
                    bundle.repository.id,
                    bundle.title,
                    bundle.model_dump_json(),
                    bundle.created_at,
                ),
            )
            for ev in bundle.evidence:
                self._conn.execute(
                    "INSERT OR REPLACE INTO evidence "
                    "(id, content_digest, epistemic_class, payload) VALUES (?, ?, ?, ?);",
                    (ev.id, ev.content_digest, ev.epistemic_class.value, ev.model_dump_json()),
                )

    def get_investigation(self, inv_id: str) -> InvestigationBundle | None:
        row = self._conn.execute(
            "SELECT payload FROM investigations WHERE id = ?;", (inv_id,)
        ).fetchone()
        return InvestigationBundle.model_validate_json(row[0]) if row else None

    def list_investigations(self) -> list[InvestigationBundle]:
        rows = self._conn.execute(
            "SELECT payload FROM investigations ORDER BY created_at DESC;"
        ).fetchall()
        return [InvestigationBundle.model_validate_json(r[0]) for r in rows]

    def save_experiment_plan(self, plan: ExperimentPlan) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO experiment_plans "
                "(id, repository_id, plan_digest, payload) VALUES (?, ?, ?, ?);",
                (plan.id, plan.repository_id, plan.plan_digest, plan.model_dump_json()),
            )

    def save_experiment_approval(self, approval: ExperimentApproval) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO experiment_approvals "
                "(plan_id, plan_digest, approved_by, approved_at, payload) VALUES (?, ?, ?, ?, ?);",
                (
                    approval.plan_id,
                    approval.plan_digest,
                    approval.approved_by,
                    approval.approved_at,
                    approval.model_dump_json(),
                ),
            )

    def save_experiment_result(self, result: ExperimentResult) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO experiment_results "
                "(id, plan_id, status, payload) VALUES (?, ?, ?, ?);",
                (result.id, result.plan_id, result.status.value, result.model_dump_json()),
            )

    def get_evidence(self, evidence_id: str) -> EvidenceItem | None:
        row = self._conn.execute(
            "SELECT payload FROM evidence WHERE id = ?;", (evidence_id,)
        ).fetchone()
        return EvidenceItem.model_validate_json(row[0]) if row else None


def import_investigation_json(raw_json: str, *, max_bytes: int = 20_000_000) -> InvestigationBundle:
    """Strictly validate an imported InvestigationBundle JSON payload."""
    if len(raw_json.encode("utf-8")) > max_bytes:
        raise ValueError(f"Investigation artifact exceeds max_bytes={max_bytes}.")
    data = json.loads(raw_json)
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"Unsupported or missing schema_version (expected {SCHEMA_VERSION!r}).")
    return InvestigationBundle.model_validate(data)
