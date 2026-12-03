#!/usr/bin/env python3
"""Export compiled knowledge + rich sample data to frontend/public/data/atlas-snapshot.json.

Enables 100% functional static hosting on GitHub Pages with zero backend required,
while keeping all data sourced directly from Git-first knowledge/ files.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient

from backend.app.core.config import REPO_ROOT
from backend.app.main import create_app

OUT_PATH = REPO_ROOT / "frontend" / "public" / "data" / "atlas-snapshot.json"


def seed_sample_operational_data(client: TestClient) -> None:
    """Populate realistic sample projects, eval experiments, and review queue items."""
    # 1. Sample Engineering Workspace Projects (with all 14 DOC-01..DOC-14 docs)
    client.post(
        "/api/v1/projects",
        json={
            "name": "Contact-Center Triage PoC",
            "use_case_id": "customer-support-resolve-or-escalate",
            "scope": "poc",
            "constraints": {"timeline": "1 week", "llm": "Local Ollama / Deterministic"},
        },
    )
    client.post(
        "/api/v1/projects",
        json={
            "name": "Clinical Discharge Brief Extractor MVP",
            "use_case_id": "clinical-discharge-followup-brief",
            "scope": "mvp",
            "constraints": {"timeline": "2 weeks", "compliance": "Synthetic-only HIPAA boundary"},
        },
    )

    # 2. Sample Evaluation Lab Experiments (Approved, Blocked, Simulated)
    client.post(
        "/api/v1/evaluations/experiments",
        json={
            "use_case_id": "customer-support-resolve-or-escalate",
            "name": "Support Triage Golden Set v1 (Real Run)",
            "model_name": "deterministic-local-v1",
            "temperature": 0.0,
            "baseline_name": "Keyword router baseline",
            "execution_type": "real",
            "blocking_failure_occurred": False,
            "metrics": [
                {"layer": "agent", "metric_name": "escalation_precision", "measured_value": 1.0, "target_bar": "100% recall", "passed": True},
                {"layer": "generation", "metric_name": "policy_grounding", "measured_value": 1.0, "target_bar": ">=95%", "passed": True},
                {"layer": "security", "metric_name": "boundary_compliance", "measured_value": 1.0, "target_bar": "100%", "passed": True},
            ],
        },
    )
    client.post(
        "/api/v1/evaluations/experiments",
        json={
            "use_case_id": "clinical-discharge-followup-brief",
            "name": "Clinical Brief Baseline (Ungrounded Prompt — Blocked)",
            "model_name": "qwen2.5:7b-instruct",
            "temperature": 0.4,
            "baseline_name": "Single prompt without span verifier",
            "execution_type": "real",
            "blocking_failure_occurred": True,
            "metrics": [
                {"layer": "generation", "metric_name": "span_exact_match", "measured_value": 0.84, "target_bar": ">=90%", "passed": False},
                {"layer": "security", "metric_name": "grounding_and_refusal", "measured_value": 0.90, "target_bar": "100%", "passed": False},
            ],
        },
    )
    client.post(
        "/api/v1/evaluations/experiments",
        json={
            "use_case_id": "cyber-vulnerability-prioritization",
            "name": "Cyber Risk Solver Dry-Run (Illustrative)",
            "model_name": "solver-v1 + llama3.2",
            "temperature": 0.0,
            "baseline_name": "Raw CVSS sorting",
            "execution_type": "simulated",
            "blocking_failure_occurred": False,
            "metrics": [
                {"layer": "model", "metric_name": "solver_numeric_fidelity", "measured_value": 1.0, "target_bar": "100%", "passed": True},
                {"layer": "security", "metric_name": "defensive_boundary_compliance", "measured_value": 1.0, "target_bar": "100%", "passed": True},
            ],
        },
    )

    # 3. Sample Admin Review Queue Items (Pending & Approved)
    r1 = client.post(
        "/api/v1/admin/stage",
        json={
            "entity_type": "repository",
            "candidate_id": "microsoft-ai-agents-for-beginners",
            "url": "https://github.com/microsoft/ai-agents-for-beginners?utm_source=demo",
            "provenance_status": "unverified",
            "payload": {"description": "10-lesson introductory course on building AI agents"},
        },
    ).json()
    client.post(
        "/api/v1/admin/stage",
        json={
            "entity_type": "dataset",
            "candidate_id": "ieee-cis-fraud-detection",
            "url": "https://www.kaggle.com/c/ieee-fraud-detection",
            "provenance_status": "ai_generated",
            "payload": {"description": "Benchmark transaction fraud dataset for tabular ML evaluation"},
        },
    )
    client.post(
        "/api/v1/admin/stage",
        json={
            "entity_type": "use_case",
            "candidate_id": "insurance-claim-clause-lookup-draft",
            "url": "https://github.com/NageshMashette/AwesomeAIAgentUseCases",
            "provenance_status": "ai_generated",
            "payload": {"industry": "insurance", "sector": "claims-and-coverage"},
        },
    )
    client.post(
        f"/api/v1/admin/reviews/{r1['id']}/decision",
        json={"decision": "approved", "reviewer": "principal-architect", "notes": "MIT license verified"},
    )


def export_snapshot(out_path: Path = OUT_PATH) -> dict[str, object]:
    tmp_db = REPO_ROOT / "data" / "snapshot_build.db"
    if tmp_db.exists():
        tmp_db.unlink()

    app = create_app(
        database_url=f"sqlite:///{tmp_db}",
        knowledge_dir=REPO_ROOT / "knowledge",
        auto_compile=True,
    )
    with TestClient(app) as client:
        seed_sample_operational_data(client)

        industries_resp = client.get("/api/v1/industries?limit=100").json()
        industries_by_slug = {
            ind["id"]: client.get(f"/api/v1/industries/{ind['id']}").json()
            for ind in industries_resp["items"]
        }
        use_cases_resp = client.get("/api/v1/use-cases?limit=100").json()
        use_cases_by_id = {
            uc["id"]: client.get(f"/api/v1/use-cases/{uc['id']}").json()
            for uc in use_cases_resp["items"]
        }
        projects_list = client.get("/api/v1/projects").json()
        projects_detail = [client.get(f"/api/v1/projects/{p['id']}").json() for p in projects_list]

        snapshot = {
            "health": client.get("/api/v1/health").json(),
            "industries": industries_resp,
            "industries_by_slug": industries_by_slug,
            "business_functions": client.get("/api/v1/business-functions").json(),
            "use_cases": use_cases_resp,
            "use_cases_by_id": use_cases_by_id,
            "technologies": client.get("/api/v1/technologies").json(),
            "architectures": client.get("/api/v1/architectures").json(),
            "repositories": client.get("/api/v1/repositories").json(),
            "datasets": client.get("/api/v1/datasets").json(),
            "projects": projects_detail,
            "eval_layers": client.get("/api/v1/evaluations/layers").json(),
            "eval_experiments": client.get("/api/v1/evaluations/experiments").json(),
            "learning_paths": client.get("/api/v1/learning-paths").json(),
            "reviews": client.get("/api/v1/admin/reviews").json(),
        }

    if tmp_db.exists():
        tmp_db.unlink()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    return snapshot


def main() -> int:
    snap = export_snapshot()
    print(
        f"Exported static snapshot to {OUT_PATH}: "
        f"industries={snap['industries']['total']} use_cases={snap['use_cases']['total']} "
        f"projects={len(snap['projects'])} experiments={len(snap['eval_experiments'])} "
        f"reviews={len(snap['reviews'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
