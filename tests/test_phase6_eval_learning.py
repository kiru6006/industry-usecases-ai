"""Phase 6 tests: AI Evaluation Lab blocking-failure gate and Learning Roadmaps."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import REPO_ROOT
from backend.app.main import create_app


@pytest.fixture
def client(tmp_path: Path):
    db_url = f"sqlite:///{tmp_path / 'phase6.db'}"
    app = create_app(database_url=db_url, knowledge_dir=REPO_ROOT / "knowledge", auto_compile=True)
    with TestClient(app) as c:
        yield c


def test_blocking_failure_forces_blocked_even_when_metrics_pass(client: TestClient):
    res = client.post(
        "/api/v1/evaluations/experiments",
        json={
            "use_case_id": "clinical-discharge-followup-brief",
            "name": "Hallucinated Diagnosis Run",
            "model_name": "qwen2.5:7b",
            "temperature": 0.0,
            "baseline_name": "Single prompt",
            "execution_type": "real",
            "blocking_failure_occurred": True,
            "metrics": [
                {"layer": "generation", "metric_name": "span_exact_match", "measured_value": 0.95, "target_bar": ">=0.90", "passed": True}
            ],
        },
    )
    assert res.status_code == 200
    assert res.json()["deployment_decision"] == "blocked"


def test_simulated_run_never_auto_approves(client: TestClient):
    res = client.post(
        "/api/v1/evaluations/experiments",
        json={
            "name": "Illustrative Simulation",
            "model_name": "mock",
            "baseline_name": "Manual",
            "execution_type": "simulated",
            "blocking_failure_occurred": False,
            "metrics": [
                {"layer": "agent", "metric_name": "escalation_precision", "measured_value": 1.0, "target_bar": ">=0.95", "passed": True}
            ],
        },
    )
    assert res.status_code == 200
    assert res.json()["deployment_decision"] == "pending"


def test_learning_paths_link_to_existing_catalog_dossiers(client: TestClient):
    data = client.get("/api/v1/learning-paths").json()
    assert len(data["layers"]) == 8
    assert len(data["roles"]) == 9
    for role in data["roles"]:
        for uc_id in role["recommended_use_cases"]:
            check = client.get(f"/api/v1/use-cases/{uc_id}")
            assert check.status_code == 200, f"Broken learning path link: {uc_id}"
