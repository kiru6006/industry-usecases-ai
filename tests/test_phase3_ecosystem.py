"""Phase 3 tests: Ecosystem libraries, FTS5 indexing, URL canonicalization, dedup, and review queue."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import REPO_ROOT
from backend.app.main import create_app


@pytest.fixture
def client(tmp_path: Path):
    db_url = f"sqlite:///{tmp_path / 'phase3.db'}"
    app = create_app(database_url=db_url, knowledge_dir=REPO_ROOT / "knowledge", auto_compile=True)
    with TestClient(app) as c:
        yield c


def test_ecosystem_libraries_populated(client: TestClient):
    techs = client.get("/api/v1/technologies").json()
    assert len(techs) == 12
    assert any(a["id"] == "xgboost-gradient-boosting" for t in techs for a in t["algorithms"])

    archs = client.get("/api/v1/architectures").json()
    assert len(archs) >= 10
    assert any(a["agent_topology_slug"] == "solver-backed" for a in archs)

    repos = client.get("/api/v1/repositories").json()
    assert len(repos) >= 6
    assert any(r["id"] == "500-ai-agents-projects" for r in repos)

    datasets = client.get("/api/v1/datasets?industry=healthcare").json()
    assert any(d["id"] == "mimic-iv" for d in datasets)


def test_fts5_searches_algorithms_and_datasets(client: TestClient):
    res = client.get("/api/v1/search?q=XGBoost").json()
    assert any(hit["entity_type"] == "algorithm" for hit in res["results"])

    ds = client.get("/api/v1/search?q=CUAD").json()
    assert any(hit["entity_type"] == "dataset" for hit in ds["results"])


def test_stage_strips_utm_deduplicates_and_requires_human_review(client: TestClient):
    payload = {
        "entity_type": "repository",
        "candidate_id": "example-agent-repo",
        "url": "https://github.com/example/agent?utm_source=chatgpt.com&ref=home",
        "provenance_status": "ai_generated",
        "payload": {"description": "Candidate agent repo"},
    }
    first = client.post("/api/v1/admin/stage", json=payload)
    assert first.status_code == 200
    body1 = first.json()
    assert body1["deduplicated"] is False
    assert body1["canonical_url"] == "https://github.com/example/agent?ref=home"
    assert body1["review_status"] == "pending"
    assert body1["provenance_status"] == "ai_generated"

    # Re-staging identical candidate deduplicates cleanly
    second = client.post("/api/v1/admin/stage", json=payload).json()
    assert second["deduplicated"] is True
    assert second["id"] == body1["id"]

    # Human approval transitions status and logs immutable audit trail
    decision = client.post(
        f"/api/v1/admin/reviews/{body1['id']}/decision",
        json={"decision": "approved", "reviewer": "principal-reviewer", "notes": "Verified license"},
    )
    assert decision.status_code == 200
    dec_body = decision.json()
    assert dec_body["review_status"] == "approved"
    assert dec_body["provenance_status"] == "expert_reviewed"

    logs = client.get("/api/v1/admin/audit-logs").json()
    actions = [entry["action"] for entry in logs]
    assert "staged_candidate" in actions
    assert "review_approved" in actions
