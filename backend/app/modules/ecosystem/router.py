"""FastAPI /api/v1 ecosystem libraries and governance administration router."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Generator
from datetime import UTC, datetime
from typing import Annotated, Any, Literal
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.catalog import BusinessFunction, Industry, Sector
from backend.app.models.ecosystem import (
    Algorithm,
    ArchitecturePattern,
    AuditLog,
    DatasetResource,
    RepositoryResource,
    ReviewQueueItem,
    Technology,
)
from scripts.validate_knowledge import validate_use_case_policies

router = APIRouter(prefix="/api/v1", tags=["ecosystem-and-governance"])


def get_db(request: Request) -> Generator[Session]:
    factory = request.app.state.session_factory
    db = factory()
    try:
        yield db
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]


def canonicalize_url(raw_url: str | None) -> str | None:
    if not raw_url:
        return None
    parsed = urlparse(raw_url.strip())
    clean_qs = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if not k.lower().startswith("utm_")
    ]
    return urlunparse(parsed._replace(query=urlencode(clean_qs), fragment=""))


def _payload_hash(payload: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


# --- Public Ecosystem Read Endpoints ---


@router.get("/technologies")
def list_technologies(db: DbSession) -> list[dict[str, Any]]:
    techs = db.scalars(select(Technology).order_by(Technology.category_order.asc())).all()
    algos = db.scalars(select(Algorithm).order_by(Algorithm.name.asc())).all()
    by_tech: dict[str, list[dict[str, Any]]] = {}
    for a in algos:
        by_tech.setdefault(a.technology_id, []).append(
            {
                "id": a.id,
                "name": a.name,
                "problem_category": a.problem_category,
                "purpose": a.purpose,
                "prerequisites": a.prerequisites_json,
                "working_principle": a.working_principle,
                "limitations": a.limitations_json,
                "metrics": a.metrics_json,
            }
        )
    return [
        {
            "id": t.id,
            "name": t.name,
            "category_order": t.category_order,
            "summary": t.summary,
            "capabilities": t.capabilities_json,
            "algorithms": by_tech.get(t.id, []),
        }
        for t in techs
    ]


@router.get("/architectures")
def list_architectures(
    db: DbSession, category: str | None = None
) -> list[dict[str, Any]]:
    stmt = select(ArchitecturePattern).order_by(ArchitecturePattern.name.asc())
    if category:
        stmt = stmt.where(ArchitecturePattern.category == category)
    rows = db.scalars(stmt).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "agent_topology_slug": p.agent_topology_slug,
            "summary": p.summary,
            "components": p.components_json,
            "advantages": p.advantages_json,
            "disadvantages": p.disadvantages_json,
            "failure_modes": p.failure_modes_json,
            "cost_profile": p.cost_profile,
        }
        for p in rows
    ]


@router.get("/repositories")
def list_repositories(
    db: DbSession,
    verification_level: str | None = None,
    requires_paid_api: bool | None = None,
) -> list[dict[str, Any]]:
    stmt = select(RepositoryResource).order_by(RepositoryResource.name.asc())
    if verification_level:
        stmt = stmt.where(RepositoryResource.verification_level == verification_level)
    if requires_paid_api is not None:
        stmt = stmt.where(RepositoryResource.requires_paid_api == requires_paid_api)
    rows = db.scalars(stmt).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "owner": r.owner,
            "url": r.url,
            "description": r.description,
            "languages": r.languages_json,
            "frameworks": r.frameworks_json,
            "license": r.license,
            "verification_level": r.verification_level,
            "provenance_status": r.provenance_status,
            "requires_paid_api": r.requires_paid_api,
            "security_notes": r.security_notes,
        }
        for r in rows
    ]


@router.get("/datasets")
def list_datasets(db: DbSession, industry: str | None = None) -> list[dict[str, Any]]:
    rows = db.scalars(select(DatasetResource).order_by(DatasetResource.name.asc())).all()
    if industry:
        rows = [d for d in rows if industry in d.industries_json]
    return [
        {
            "id": d.id,
            "name": d.name,
            "source_platform": d.source_platform,
            "url": d.url,
            "format": d.format,
            "size_label": d.size_label,
            "license": d.license,
            "access_restrictions": d.access_restrictions,
            "privacy_notes": d.privacy_notes,
            "synthetic_alternative": d.synthetic_alternative,
            "industries": d.industries_json,
            "verification_level": d.verification_level,
        }
        for d in rows
    ]


# --- Governance & Sandboxed Ingestion Staging Endpoints ---


class ValidatePayloadRequest(BaseModel):
    front_matter: dict[str, Any]
    markdown_body: str = "## Job\n\n## Evaluation\n"


class StageCandidateRequest(BaseModel):
    entity_type: Literal["repository", "dataset", "use_case"]
    candidate_id: str = Field(..., min_length=2, max_length=120)
    url: str | None = None
    provenance_status: Literal["ai_generated", "unverified"] = "ai_generated"
    payload: dict[str, Any]


class ReviewDecisionRequest(BaseModel):
    decision: Literal["approved", "rejected", "revision_requested"]
    reviewer: str = Field(default="local-admin", min_length=2)
    notes: str = ""


@router.post("/admin/validate")
def validate_dossier_payload(req: ValidatePayloadRequest, db: DbSession) -> dict[str, Any]:
    industry_ids = set(db.scalars(select(Industry.id)).all())
    sector_map = {s.id: s.industry_id for s in db.scalars(select(Sector)).all()}
    fn_ids = set(db.scalars(select(BusinessFunction.id)).all())

    errs = validate_use_case_policies(
        fm=req.front_matter,
        body=req.markdown_body,
        file_label=f"{req.front_matter.get('id', 'submitted')}.md",
        industry_ids=industry_ids,
        sector_to_industry=sector_map,
        function_ids=fn_ids,
    )
    return {
        "valid": len(errs) == 0,
        "error_count": len(errs),
        "errors": [{"rule": e.rule, "message": e.message} for e in errs],
    }


@router.post("/admin/stage")
def stage_candidate(req: StageCandidateRequest, db: DbSession) -> dict[str, Any]:
    clean_url = canonicalize_url(req.url)
    payload = dict(req.payload)
    if clean_url:
        payload["url"] = clean_url
    h = _payload_hash({"entity_type": req.entity_type, "candidate_id": req.candidate_id, "payload": payload})

    existing = db.scalar(select(ReviewQueueItem).where(ReviewQueueItem.content_hash == h))
    if existing is not None:
        return {"id": existing.id, "deduplicated": True, "review_status": existing.review_status}

    item = ReviewQueueItem(
        entity_type=req.entity_type,
        candidate_id=req.candidate_id,
        canonical_url=clean_url,
        content_hash=h,
        payload_json=payload,
        provenance_status=req.provenance_status,
        review_status="pending",
    )
    db.add(item)
    db.add(
        AuditLog(
            actor="ingestion-pipeline",
            action="staged_candidate",
            entity_type=req.entity_type,
            entity_id=req.candidate_id,
            metadata_json={"queue_id": item.id, "provenance": req.provenance_status, "url": clean_url},
        )
    )
    db.commit()
    return {
        "id": item.id,
        "deduplicated": False,
        "canonical_url": clean_url,
        "provenance_status": item.provenance_status,
        "review_status": item.review_status,
    }


@router.get("/admin/reviews")
def list_reviews(
    db: DbSession,
    status: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    stmt = select(ReviewQueueItem).order_by(ReviewQueueItem.created_at.desc())
    if status:
        stmt = stmt.where(ReviewQueueItem.review_status == status)
    rows = db.scalars(stmt).all()
    return [
        {
            "id": r.id,
            "entity_type": r.entity_type,
            "candidate_id": r.candidate_id,
            "canonical_url": r.canonical_url,
            "provenance_status": r.provenance_status,
            "review_status": r.review_status,
            "reviewer": r.reviewer,
            "review_notes": r.review_notes,
            "payload": r.payload_json,
            "created_at": r.created_at,
            "reviewed_at": r.reviewed_at,
        }
        for r in rows
    ]


@router.post("/admin/reviews/{review_id}/decision")
def decide_review(review_id: str, req: ReviewDecisionRequest, db: DbSession) -> dict[str, Any]:
    item = db.get(ReviewQueueItem, review_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Review queue item '{review_id}' not found")

    item.review_status = req.decision
    item.reviewer = req.reviewer
    item.review_notes = req.notes
    item.reviewed_at = datetime.now(UTC)
    if req.decision == "approved":
        item.provenance_status = "expert_reviewed"

    db.add(
        AuditLog(
            actor=req.reviewer,
            action=f"review_{req.decision}",
            entity_type=item.entity_type,
            entity_id=item.candidate_id,
            metadata_json={"queue_id": item.id, "notes": req.notes},
        )
    )
    db.commit()
    return {
        "id": item.id,
        "review_status": item.review_status,
        "provenance_status": item.provenance_status,
        "reviewer": item.reviewer,
    }


@router.get("/admin/audit-logs")
def list_audit_logs(db: DbSession, limit: int = Query(default=50, ge=1, le=200)) -> list[dict[str, Any]]:
    rows = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)).all()
    return [
        {
            "id": a.id,
            "actor": a.actor,
            "action": a.action,
            "entity_type": a.entity_type,
            "entity_id": a.entity_id,
            "metadata": a.metadata_json,
            "created_at": a.created_at,
        }
        for a in rows
    ]
