"""Phase 5 tests: Engineering Workspace, DOC-01..DOC-14 generation, safety propagation, ZIP export."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import REPO_ROOT
from backend.app.main import create_app


@pytest.fixture
def client(tmp_path: Path):
    db_url = f"sqlite:///{tmp_path / 'phase5.db'}"
    app = create_app(database_url=db_url, knowledge_dir=REPO_ROOT / "knowledge", auto_compile=True)
    with TestClient(app) as c:
        yield c


def test_create_project_generates_14_docs_with_healthcare_safety_and_zip(client: TestClient):
    res = client.post(
        "/api/v1/projects",
        json={
            "name": "Clinical Discharge Brief PoC",
            "use_case_id": "clinical-discharge-followup-brief",
            "scope": "poc",
        },
    )
    assert res.status_code == 200
    proj = res.json()
    assert len(proj["documents"]) == 14
    assert len(proj["tasks"]) == 4

    docs_by_code = {d["doc_code"]: d for d in proj["documents"]}
    assert "HIPAA" in docs_by_code["DOC-09"]["content_markdown"]
    assert "HIPAA" in docs_by_code["DOC-13"]["content_markdown"]

    # Edit DOC-01 and verify version increment + human_edited provenance
    upd = client.put(
        f"/api/v1/projects/{proj['id']}/documents/DOC-01",
        json={"content_markdown": "# DOC-01: Updated Business Requirements\nCustom human note."},
    )
    assert upd.status_code == 200
    assert upd.json()["version"] == 2
    assert upd.json()["provenance_status"] == "human_edited"

    # Export coding kit ZIP
    zip_res = client.get(f"/api/v1/projects/{proj['id']}/export")
    assert zip_res.status_code == 200
    assert zip_res.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(zip_res.content)) as zf:
        names = set(zf.namelist())
        assert "CLAUDE.md" in names
        assert "AGENTS.md" in names
        assert "metadata.yaml" in names
        assert "specs/DOC-01.md" in names
        assert "specs/DOC-14.md" in names
