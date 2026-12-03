"""Phase 4 tests: Deterministic No-AI Necessity Matrix and Feasibility Hard-Gates."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import REPO_ROOT
from backend.app.main import create_app


@pytest.fixture
def client(tmp_path: Path):
    db_url = f"sqlite:///{tmp_path / 'phase4.db'}"
    app = create_app(database_url=db_url, knowledge_dir=REPO_ROOT / "knowledge", auto_compile=True)
    with TestClient(app) as c:
        yield c


@pytest.mark.parametrize("situation", ["fixed_rules", "repetitive_transfer", "simple_reporting"])
def test_no_ai_recommended_for_deterministic_tasks(client: TestClient, situation: str):
    res = client.post(
        "/api/v1/ai/assess",
        json={
            "industry": "finance",
            "situation_type": situation,
            "problem_statement": "Compute monthly totals from clean SQL ledger tables",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["is_ai_recommended"] is False
    assert "No AI" in body["recommended_approach"]


def test_feasibility_surfaces_regulatory_gates_even_at_high_score(client: TestClient):
    res = client.post(
        "/api/v1/ai/feasibility",
        json={
            "industry": "healthcare",
            "problem_statement": "Draft patient discharge instructions",
            "sensitivity": "regulated",
            "irreversible_actions": True,
            "business_value": 95,
            "data_readiness": 90,
            "ai_suitability": 95,
            "technical_feasibility": 90,
            "risk_controllability": 90,
            "measurable_outcomes": 95,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["weighted_score"] > 90
    assert any("REGULATED-DATA-GATE" in g for g in body["regulatory_gates"])
    assert any("HUMAN-APPROVAL-GATE" in g for g in body["regulatory_gates"])
    assert "Conditional" in body["verdict"]
