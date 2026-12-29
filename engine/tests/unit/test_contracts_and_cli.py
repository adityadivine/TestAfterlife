"""Unit tests for canonical contracts and CLI doctor command."""

from typer.testing import CliRunner

from testafterlife.cli.main import app
from testafterlife.contracts import (
    EpistemicClass,
    ExperimentPlan,
    RepositoryRecord,
    TransplantationMode,
)

runner = CliRunner()


def test_cli_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "testafterlife 0.1.0" in result.stdout


def test_cli_doctor_json() -> None:
    result = runner.invoke(app, ["doctor", "--json"])
    assert result.exit_code == 0
    assert '"deterministic_ready"' in result.stdout
    assert '"git"' in result.stdout


def test_experiment_plan_digest_is_deterministic_and_tamper_evident() -> None:
    plan = ExperimentPlan(
        id="exp-1",
        repository_id="repo-1",
        test_version_id="tv-1",
        source_revision="aaa111",
        target_revision="bbb222",
        mode=TransplantationMode.EXACT,
        command=["pytest", "tests/test_x.py"],
        container_image="python:3.12-slim",
    ).seal()
    original_digest = plan.plan_digest
    assert original_digest.startswith("sha256:")
    assert plan.compute_digest() == original_digest

    # Mutating any field invalidates the digest.
    plan.network_policy = "bridge"
    assert plan.compute_digest() != original_digest


def test_repository_contract_defaults() -> None:
    repo = RepositoryRecord(
        id="repo-demo",
        name="demo",
        source_type="synthetic",
        location="fixtures/demo",
        is_synthetic=True,
    )
    assert repo.schema_version == "v1"
    assert repo.is_synthetic is True
    assert EpistemicClass.OBSERVED.value == "OBSERVED"


def test_cross_runtime_repository_v1_fixture_parity() -> None:
    from pathlib import Path

    fixture = Path(__file__).resolve().parents[3] / "packages/contracts/examples/repository-v1.json"
    parsed = RepositoryRecord.model_validate_json(fixture.read_text(encoding="utf-8"))
    assert parsed.id == "repo-synthetic-001"
    assert parsed.schema_version == "v1"
    assert parsed.is_synthetic is True


def test_cli_scan_current_repo_json() -> None:
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[3]
    result = runner.invoke(app, ["scan", str(repo_root), "--max-commits", "3", "--json"])
    assert result.exit_code == 0
    assert '"commits_scanned"' in result.stdout
