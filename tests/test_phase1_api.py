"""Phase 1 integration tests: SQLite WAL, idempotent compiler, FTS5 search, and REST APIs."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.compiler.compile_knowledge import compile_knowledge
from backend.app.core.config import REPO_ROOT
from backend.app.core.database import build_engine
from backend.app.main import create_app


@pytest.fixture
def temp_db_url(tmp_path: Path) -> str:
    return f"sqlite:///{tmp_path / 'test_atlas.db'}"


@pytest.fixture
def client(temp_db_url: str):
    app = create_app(database_url=temp_db_url, knowledge_dir=REPO_ROOT / "knowledge", auto_compile=True)
    with TestClient(app) as c:
        yield c


def test_compiler_is_idempotent(temp_db_url: str):
    engine = build_engine(temp_db_url)
    try:
        first = compile_knowledge(engine, REPO_ROOT / "knowledge")
        second = compile_knowledge(engine, REPO_ROOT / "knowledge")
    finally:
        engine.dispose()

    assert first.industries == 32
    assert first.sectors == 61
    assert first.business_functions == 18
    assert first.use_cases == 12
    assert first.versions_created == 12
    assert second.compile_hash == first.compile_hash
    assert second.versions_created == 0


def test_health_endpoint(client: TestClient):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database_dialect"] == "sqlite"
    assert body["llm_provider"] == "none"
    assert body["industries_count"] == 32
    assert body["sectors_count"] == 61
    assert body["use_cases_count"] == 12


def test_industries_and_detail(client: TestClient):
    res = client.get("/api/v1/industries?limit=10")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 32
    assert len(data["items"]) == 10

    hc = client.get("/api/v1/industries/healthcare")
    assert hc.status_code == 200
    hc_body = hc.json()
    assert hc_body["id"] == "healthcare"
    assert hc_body["sector_count"] == 3
    assert hc_body["use_case_count"] == 1
    assert hc_body["use_cases"][0]["id"] == "clinical-discharge-followup-brief"


def test_use_cases_filtering_and_detail(client: TestClient):
    res = client.get("/api/v1/use-cases?sensitivity=regulated")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 3
    ids = {item["id"] for item in body["items"]}
    assert "clinical-discharge-followup-brief" in ids
    assert "legal-nda-clause-extraction" in ids
    assert "hr-resume-skill-evidence-screen" in ids

    all_res = client.get("/api/v1/use-cases?limit=50").json()
    patterns = {item["primary_pattern"] for item in all_res["items"]}
    assert {
        "single-tool-agent",
        "extract-cite-verify",
        "retrieve-draft-escalate",
        "role-crew",
        "supervisor",
        "solver-backed",
        "counterparty",
        "ui-operator",
    }.issubset(patterns)

    detail = client.get("/api/v1/use-cases/cyber-vulnerability-prioritization")
    assert detail.status_code == 200
    uc = detail.json()
    assert uc["primary_pattern"] == "solver-backed"
    assert uc["sector_context"]["id"] == "exposure"
    assert len(uc["versions"]) == 1


def test_compare_use_cases(client: TestClient):
    res = client.get(
        "/api/v1/use-cases/compare?ids=customer-support-resolve-or-escalate,clinical-discharge-followup-brief"
    )
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 2

    bad = client.get("/api/v1/use-cases/compare?ids=customer-support-resolve-or-escalate")
    assert bad.status_code == 400
    assert bad.headers["content-type"].startswith("application/problem+json")


def test_fts5_global_search(client: TestClient):
    res = client.get("/api/v1/search?q=discharge+medication")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] >= 1
    ids = [r["entity_id"] for r in body["results"]]
    assert "clinical-discharge-followup-brief" in ids


def test_rfc7807_not_found(client: TestClient):
    res = client.get("/api/v1/use-cases/does-not-exist")
    assert res.status_code == 404
    assert res.headers["content-type"].startswith("application/problem+json")
    body = res.json()
    assert body["status"] == 404
    assert body["instance"] == "/api/v1/use-cases/does-not-exist"
