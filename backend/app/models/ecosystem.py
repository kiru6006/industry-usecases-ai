"""SQLAlchemy 2.0 ORM models for ecosystem libraries and governance review queue."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Technology(Base):
    __tablename__ = "technologies"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category_order: Mapped[int] = mapped_column(Integer, nullable=False, default=99)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    capabilities_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)


class Algorithm(Base):
    __tablename__ = "algorithms"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    technology_id: Mapped[str] = mapped_column(ForeignKey("technologies.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    problem_category: Mapped[str] = mapped_column(String(200), nullable=False)
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    prerequisites_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    working_principle: Mapped[str] = mapped_column(Text, nullable=False)
    limitations_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    metrics_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)


class ArchitecturePattern(Base):
    __tablename__ = "architecture_patterns"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    agent_topology_slug: Mapped[str | None] = mapped_column(String(64), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    components_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    advantages_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    disadvantages_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    failure_modes_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    cost_profile: Mapped[str] = mapped_column(String(64), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)


class RepositoryResource(Base):
    __tablename__ = "repositories"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    owner: Mapped[str] = mapped_column(String(120), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    languages_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    frameworks_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    license: Mapped[str] = mapped_column(String(120), nullable=False)
    verification_level: Mapped[str] = mapped_column(String(8), nullable=False)
    provenance_status: Mapped[str] = mapped_column(String(32), nullable=False)
    requires_paid_api: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    security_notes: Mapped[str] = mapped_column(Text, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)


class DatasetResource(Base):
    __tablename__ = "datasets"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    source_platform: Mapped[str] = mapped_column(String(120), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    format: Mapped[str] = mapped_column(String(120), nullable=False)
    size_label: Mapped[str] = mapped_column(String(200), nullable=False)
    license: Mapped[str] = mapped_column(String(160), nullable=False)
    access_restrictions: Mapped[str] = mapped_column(Text, nullable=False)
    privacy_notes: Mapped[str] = mapped_column(Text, nullable=False)
    synthetic_alternative: Mapped[str] = mapped_column(Text, nullable=False)
    industries_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    verification_level: Mapped[str] = mapped_column(String(8), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)


class ReviewQueueItem(Base):
    __tablename__ = "review_queue_items"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid4()))
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)
    candidate_id: Mapped[str] = mapped_column(String(120), nullable=False)
    canonical_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    payload_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    validation_errors_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    provenance_status: Mapped[str] = mapped_column(String(32), nullable=False, default="ai_generated")
    review_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    reviewer: Mapped[str | None] = mapped_column(String(120), nullable=True)
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid4()))
    actor: Mapped[str] = mapped_column(String(120), nullable=False)
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(120), nullable=False)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class OpportunityAssessment(Base):
    __tablename__ = "opportunity_assessments"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid4()))
    industry: Mapped[str] = mapped_column(String(64), nullable=False)
    problem_statement: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_approach: Mapped[str] = mapped_column(String(160), nullable=False)
    is_ai_recommended: Mapped[bool] = mapped_column(Boolean, nullable=False)
    weighted_score: Mapped[float] = mapped_column(nullable=False)
    verdict: Mapped[str] = mapped_column(String(64), nullable=False)
    dimensions_json: Mapped[dict[str, int]] = mapped_column(JSON, nullable=False)
    weights_json: Mapped[dict[str, float]] = mapped_column(JSON, nullable=False)
    regulatory_gates_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
