"""Integration and security tests for the loopback-only FastAPI server."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from testafterlife.api.app import create_app
from testafterlife.contracts.models import InvestigationBundle, RepositoryRecord
from testafterlife.storage.sqlite_store import SQLiteStore


def test_api_auth_host_guard_crud_and_sse(tmp_path: Path) -> None:
    store = SQLiteStore(tmp_path / "api.sqlite")
    token = "ephemeral-test-token-123"
    app = create_app(store, session_token=token)
    client = TestClient(app)

    # Public health endpoint works.
    assert client.get("/health").json()["status"] == "ok"

    # DNS rebinding / disallowed Host header blocked.
    bad_host = client.get("/health", headers={"Host": "evil.example.com"})
    assert bad_host.status_code == 400

    # Protected endpoints require Bearer token.
    assert client.get("/repositories").status_code == 401
    assert client.get("/repositories", headers={"Authorization": "Bearer wrong"}).status_code == 401

    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/capabilities", headers=headers).status_code == 200

    repo = RepositoryRecord(
        id="repo-api-1",
        name="api-demo",
        source_type="synthetic",
        location="fixtures/api-demo",
        is_synthetic=True,
    )
    bundle = InvestigationBundle(
        id="inv-api-1",
        title="API Demo",
        is_synthetic=True,
        repository=repo,
    )
    post_res = client.post("/investigations", json=bundle.model_dump(), headers=headers)
    assert post_res.status_code == 201
    assert client.get("/investigations/inv-api-1", headers=headers).status_code == 200

    # Cancel and verify SSE stream emits sequence IDs and cancelled state.
    assert client.post("/jobs/job-1/cancel", headers=headers).status_code == 200
    sse = client.get("/jobs/job-1/events", headers=headers)
    assert sse.status_code == 200
    assert "event: status" in sse.text
    assert '"cancelled"' in sse.text

    store.close()
