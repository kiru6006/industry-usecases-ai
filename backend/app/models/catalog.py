"""SQLAlchemy 2.0 ORM models for compiled knowledge catalog."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Industry(Base):
    __tablename__ = "industries"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    buyer: Mapped[str] = mapped_column(String(200), nullable=False)
    default_sensitivity: Mapped[str] = mapped_column(String(32), nullable=False)
    liability_statement: Mapped[str] = mapped_column(Text, nullable=False)
    regulations_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    isic_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    naics_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    nic_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    sectors: Mapped[list[Sector]] = relationship(back_populates="industry", cascade="all, delete-orphan")


class Sector(Base):
    __tablename__ = "sectors"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    industry_id: Mapped[str] = mapped_column(ForeignKey("industries.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    buyer: Mapped[str] = mapped_column(String(200), nullable=False)
    system_of_record: Mapped[str] = mapped_column(Text, nullable=False)
    sensitivity: Mapped[str] = mapped_column(String(32), nullable=False)
    first_job: Mapped[str] = mapped_column(Text, nullable=False)
    default_pattern: Mapped[str] = mapped_column(String(64), nullable=False)
    week_one_boundary: Mapped[str] = mapped_column(Text, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    industry: Mapped[Industry] = relationship(back_populates="sectors")


class BusinessFunction(Base):
    __tablename__ = "business_functions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    ai_opportunities_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class UseCase(Base):
    __tablename__ = "use_cases"
    __table_args__ = (
        Index("ix_use_cases_industry_sector", "primary_industry_id", "primary_sector_id"),
        Index("ix_use_cases_status_tier", "editorial_status", "completeness_tier"),
        Index("ix_use_cases_diff_sens", "difficulty", "sensitivity"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0", nullable=False)

    primary_industry_id: Mapped[str] = mapped_column(ForeignKey("industries.id"), nullable=False)
    primary_sector_id: Mapped[str] = mapped_column(ForeignKey("sectors.id"), nullable=False)
    primary_pattern: Mapped[str] = mapped_column(String(64), nullable=False)

    editorial_status: Mapped[str] = mapped_column(String(32), nullable=False)
    completeness_tier: Mapped[str] = mapped_column(String(32), nullable=False)
    verification_level: Mapped[str] = mapped_column(String(8), nullable=False)
    provenance_status: Mapped[str] = mapped_column(String(32), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(32), nullable=False)
    sensitivity: Mapped[str] = mapped_column(String(32), nullable=False)
    supersedes_id: Mapped[str | None] = mapped_column(String(64), nullable=True)

    secondary_industries_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    business_functions_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    technologies_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    algorithms_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    patterns_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    frameworks_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    actors_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    job_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    ai_assessment_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    boundary_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    topology_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    data_contract_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    state_contract_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    controls_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    evaluation_spec_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    stack_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    references_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    week_one_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    related_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)

    markdown_body: Mapped[str] = mapped_column(Text, nullable=False)
    source_file_path: Mapped[str] = mapped_column(String(255), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    versions: Mapped[list[UseCaseVersion]] = relationship(
        back_populates="use_case", cascade="all, delete-orphan"
    )


class UseCaseVersion(Base):
    __tablename__ = "use_case_versions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid4()))
    use_case_id: Mapped[str] = mapped_column(ForeignKey("use_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    version_label: Mapped[str] = mapped_column(String(32), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    snapshot_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    use_case: Mapped[UseCase] = relationship(back_populates="versions")


class CompileMetadata(Base):
    __tablename__ = "compile_metadata"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default="singleton")
    compile_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    industries_count: Mapped[int] = mapped_column(nullable=False, default=0)
    sectors_count: Mapped[int] = mapped_column(nullable=False, default=0)
    functions_count: Mapped[int] = mapped_column(nullable=False, default=0)
    use_cases_count: Mapped[int] = mapped_column(nullable=False, default=0)
    compiled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
