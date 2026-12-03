"""Pydantic v2 API response schemas for catalog and search."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class PaginatedResponse[T](BaseModel):
    items: list[T]
    total: int
    limit: int
    offset: int


class HealthResponse(BaseModel):
    status: str
    database_dialect: str
    auth_mode: str
    llm_provider: str
    compile_hash: str | None
    industries_count: int
    sectors_count: int
    use_cases_count: int


class SectorOut(BaseModel):
    id: str
    industry_id: str
    name: str
    buyer: str
    system_of_record: str
    sensitivity: str
    first_job: str
    default_pattern: str
    week_one_boundary: str


class IndustrySummary(BaseModel):
    id: str
    name: str
    summary: str
    buyer: str
    default_sensitivity: str
    liability_statement: str
    regulations: list[str]
    sector_count: int
    use_case_count: int


class IndustryDetail(IndustrySummary):
    sectors: list[SectorOut]
    use_cases: list[UseCaseSummary]


class BusinessFunctionOut(BaseModel):
    id: str
    name: str
    description: str
    ai_opportunities: list[str]
    use_case_count: int


class UseCaseSummary(BaseModel):
    id: str
    title: str
    summary: str
    version: str
    industry: str
    sector: str
    primary_pattern: str
    status: str
    completeness_tier: str
    verification_level: str
    provenance_status: str
    difficulty: str
    sensitivity: str
    business_functions: list[str]
    technologies: list[str]
    frameworks: dict[str, Any]
    updated_at: datetime


class UseCaseVersionOut(BaseModel):
    version_label: str
    content_hash: str
    created_at: datetime


class UseCaseDetail(UseCaseSummary):
    secondary_industries: list[str]
    algorithms: list[str]
    patterns: list[str]
    actors: dict[str, Any]
    job: dict[str, Any]
    ai_assessment: dict[str, Any]
    boundary: dict[str, Any]
    topology: dict[str, Any]
    data: dict[str, Any]
    state: dict[str, Any]
    controls: dict[str, Any]
    evaluation: dict[str, Any]
    stack: dict[str, Any]
    references: list[dict[str, Any]]
    week_one: dict[str, Any]
    related: list[str]
    supersedes: str | None
    markdown_body: str
    sector_context: SectorOut | None
    versions: list[UseCaseVersionOut]


class SearchResultOut(BaseModel):
    entity_type: str
    entity_id: str
    title: str
    summary: str
    snippet: str
    rank: float


class SearchResponse(BaseModel):
    query: str
    total: int
    results: list[SearchResultOut]
