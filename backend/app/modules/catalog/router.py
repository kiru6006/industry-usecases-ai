"""FastAPI /api/v1 catalog, taxonomy, and FTS5 search router."""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.catalog import (
    BusinessFunction,
    CompileMetadata,
    Industry,
    Sector,
    UseCase,
)
from backend.app.schemas.catalog import (
    BusinessFunctionOut,
    HealthResponse,
    IndustryDetail,
    IndustrySummary,
    PaginatedResponse,
    SearchResponse,
    SearchResultOut,
    SectorOut,
    UseCaseDetail,
    UseCaseSummary,
    UseCaseVersionOut,
)
from backend.app.search.fts import search_fts5

router = APIRouter(prefix="/api/v1", tags=["catalog"])


def get_db(request: Request) -> Generator[Session]:
    factory = request.app.state.session_factory
    db = factory()
    try:
        yield db
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]


def _to_sector_out(s: Sector) -> SectorOut:
    return SectorOut(
        id=s.id,
        industry_id=s.industry_id,
        name=s.name,
        buyer=s.buyer,
        system_of_record=s.system_of_record,
        sensitivity=s.sensitivity,
        first_job=s.first_job,
        default_pattern=s.default_pattern,
        week_one_boundary=s.week_one_boundary,
    )


def _to_uc_summary(u: UseCase) -> UseCaseSummary:
    return UseCaseSummary(
        id=u.id,
        title=u.title,
        summary=u.summary,
        version=u.version,
        industry=u.primary_industry_id,
        sector=u.primary_sector_id,
        primary_pattern=u.primary_pattern,
        status=u.editorial_status,
        completeness_tier=u.completeness_tier,
        verification_level=u.verification_level,
        provenance_status=u.provenance_status,
        difficulty=u.difficulty,
        sensitivity=u.sensitivity,
        business_functions=u.business_functions_json,
        technologies=u.technologies_json,
        frameworks=u.frameworks_json,
        updated_at=u.updated_at,
    )


def _to_uc_detail(u: UseCase, sector: Sector | None) -> UseCaseDetail:
    return UseCaseDetail(
        **_to_uc_summary(u).model_dump(),
        secondary_industries=u.secondary_industries_json,
        algorithms=u.algorithms_json,
        patterns=u.patterns_json,
        actors=u.actors_json,
        job=u.job_json,
        ai_assessment=u.ai_assessment_json,
        boundary=u.boundary_json,
        topology=u.topology_json,
        data=u.data_contract_json,
        state=u.state_contract_json,
        controls=u.controls_json,
        evaluation=u.evaluation_spec_json,
        stack=u.stack_json,
        references=u.references_json,
        week_one=u.week_one_json,
        related=u.related_json,
        supersedes=u.supersedes_id,
        markdown_body=u.markdown_body,
        sector_context=_to_sector_out(sector) if sector else None,
        versions=[
            UseCaseVersionOut(
                version_label=v.version_label,
                content_hash=v.content_hash,
                created_at=v.created_at,
            )
            for v in u.versions
        ],
    )


@router.get("/health", response_model=HealthResponse)
def health(db: DbSession) -> HealthResponse:
    meta = db.get(CompileMetadata, "singleton")
    dialect = db.bind.dialect.name if db.bind else "unknown"
    return HealthResponse(
        status="ok",
        database_dialect=dialect,
        auth_mode=settings.auth_mode,
        llm_provider=settings.llm_provider,
        compile_hash=meta.compile_hash if meta else None,
        industries_count=meta.industries_count if meta else 0,
        sectors_count=meta.sectors_count if meta else 0,
        use_cases_count=meta.use_cases_count if meta else 0,
    )


@router.get("/industries", response_model=PaginatedResponse[IndustrySummary])
def list_industries(
    db: DbSession,
    search: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> PaginatedResponse[IndustrySummary]:
    stmt = select(Industry).order_by(Industry.name.asc())
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(Industry.name.ilike(pattern) | Industry.summary.ilike(pattern))

    all_rows = db.scalars(stmt).all()
    total = len(all_rows)
    page = all_rows[offset : offset + limit]

    sec_counts = dict(
        db.execute(select(Sector.industry_id, func.count(Sector.id)).group_by(Sector.industry_id)).all()
    )
    uc_counts = dict(
        db.execute(
            select(UseCase.primary_industry_id, func.count(UseCase.id))
            .where(UseCase.editorial_status != "draft")
            .group_by(UseCase.primary_industry_id)
        ).all()
    )

    return PaginatedResponse(
        items=[
            IndustrySummary(
                id=i.id,
                name=i.name,
                summary=i.summary,
                buyer=i.buyer,
                default_sensitivity=i.default_sensitivity,
                liability_statement=i.liability_statement,
                regulations=i.regulations_json,
                sector_count=int(sec_counts.get(i.id, 0)),
                use_case_count=int(uc_counts.get(i.id, 0)),
            )
            for i in page
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/industries/{slug}", response_model=IndustryDetail)
def get_industry(slug: str, db: DbSession) -> IndustryDetail:
    ind = db.get(Industry, slug)
    if ind is None:
        raise HTTPException(status_code=404, detail=f"Industry '{slug}' not found")

    sectors = db.scalars(select(Sector).where(Sector.industry_id == slug).order_by(Sector.name.asc())).all()
    use_cases = db.scalars(
        select(UseCase)
        .where(UseCase.primary_industry_id == slug, UseCase.editorial_status != "draft")
        .order_by(UseCase.title.asc())
    ).all()

    return IndustryDetail(
        id=ind.id,
        name=ind.name,
        summary=ind.summary,
        buyer=ind.buyer,
        default_sensitivity=ind.default_sensitivity,
        liability_statement=ind.liability_statement,
        regulations=ind.regulations_json,
        sector_count=len(sectors),
        use_case_count=len(use_cases),
        sectors=[_to_sector_out(s) for s in sectors],
        use_cases=[_to_uc_summary(u) for u in use_cases],
    )


@router.get("/sectors", response_model=PaginatedResponse[SectorOut])
def list_sectors(
    db: DbSession,
    industry: str | None = None,
    sensitivity: str | None = None,
    pattern: str | None = None,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> PaginatedResponse[SectorOut]:
    stmt = select(Sector).order_by(Sector.industry_id.asc(), Sector.name.asc())
    if industry:
        stmt = stmt.where(Sector.industry_id == industry)
    if sensitivity:
        stmt = stmt.where(Sector.sensitivity == sensitivity)
    if pattern:
        stmt = stmt.where(Sector.default_pattern == pattern)

    rows = db.scalars(stmt).all()
    return PaginatedResponse(
        items=[_to_sector_out(s) for s in rows[offset : offset + limit]],
        total=len(rows),
        limit=limit,
        offset=offset,
    )


@router.get("/business-functions", response_model=PaginatedResponse[BusinessFunctionOut])
def list_business_functions(db: DbSession) -> PaginatedResponse[BusinessFunctionOut]:
    fns = db.scalars(select(BusinessFunction).order_by(BusinessFunction.name.asc())).all()
    all_ucs = db.scalars(select(UseCase).where(UseCase.editorial_status != "draft")).all()

    counts: dict[str, int] = {}
    for uc in all_ucs:
        for fn_id in uc.business_functions_json:
            counts[fn_id] = counts.get(fn_id, 0) + 1

    items = [
        BusinessFunctionOut(
            id=f.id,
            name=f.name,
            description=f.description,
            ai_opportunities=f.ai_opportunities_json,
            use_case_count=counts.get(f.id, 0),
        )
        for f in fns
    ]
    return PaginatedResponse(items=items, total=len(items), limit=len(items) or 1, offset=0)


@router.get("/use-cases", response_model=PaginatedResponse[UseCaseSummary])
def list_use_cases(
    db: DbSession,
    industry: str | None = None,
    sector: str | None = None,
    function: str | None = None,
    pattern: str | None = None,
    technology: str | None = None,
    difficulty: str | None = None,
    sensitivity: str | None = None,
    tier: str | None = None,
    status: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> PaginatedResponse[UseCaseSummary]:
    stmt = select(UseCase).order_by(UseCase.title.asc())
    if status:
        stmt = stmt.where(UseCase.editorial_status == status)
    else:
        stmt = stmt.where(UseCase.editorial_status != "draft")

    if industry:
        stmt = stmt.where(UseCase.primary_industry_id == industry)
    if sector:
        stmt = stmt.where(UseCase.primary_sector_id == sector)
    if pattern:
        stmt = stmt.where(UseCase.primary_pattern == pattern)
    if difficulty:
        stmt = stmt.where(UseCase.difficulty == difficulty)
    if sensitivity:
        stmt = stmt.where(UseCase.sensitivity == sensitivity)
    if tier:
        stmt = stmt.where(UseCase.completeness_tier == tier)

    rows = db.scalars(stmt).all()
    if function:
        rows = [u for u in rows if function in u.business_functions_json]
    if technology:
        rows = [u for u in rows if technology in u.technologies_json]

    return PaginatedResponse(
        items=[_to_uc_summary(u) for u in rows[offset : offset + limit]],
        total=len(rows),
        limit=limit,
        offset=offset,
    )


@router.get("/use-cases/compare", response_model=list[UseCaseDetail])
def compare_use_cases(
    db: DbSession,
    ids: str = Query(..., description="Comma-separated list of 2 to 4 use-case IDs"),
) -> list[UseCaseDetail]:
    id_list = [x.strip() for x in ids.split(",") if x.strip()]
    if len(id_list) < 2 or len(id_list) > 4:
        raise HTTPException(status_code=400, detail="Provide between 2 and 4 comma-separated use-case IDs")

    results: list[UseCaseDetail] = []
    for uc_id in id_list:
        uc = db.get(UseCase, uc_id)
        if uc is None:
            raise HTTPException(status_code=404, detail=f"Use case '{uc_id}' not found")
        sec = db.get(Sector, uc.primary_sector_id)
        results.append(_to_uc_detail(uc, sec))
    return results


@router.get("/use-cases/{uc_id}", response_model=UseCaseDetail)
def get_use_case(uc_id: str, db: DbSession) -> UseCaseDetail:
    uc = db.get(UseCase, uc_id)
    if uc is None:
        raise HTTPException(status_code=404, detail=f"Use case '{uc_id}' not found")
    sec = db.get(Sector, uc.primary_sector_id)
    return _to_uc_detail(uc, sec)


@router.get("/search", response_model=SearchResponse)
def global_search(
    db: DbSession,
    q: str = Query(..., min_length=1, max_length=200),
    types: str | None = None,
    limit: int = Query(default=20, ge=1, le=50),
) -> SearchResponse:
    type_list = [t.strip() for t in types.split(",") if t.strip()] if types else None
    hits = search_fts5(db, q, entity_types=type_list, limit=limit)
    return SearchResponse(
        query=q,
        total=len(hits),
        results=[
            SearchResultOut(
                entity_type=h.entity_type,
                entity_id=h.entity_id,
                title=h.title,
                summary=h.summary,
                snippet=h.snippet,
                rank=h.rank,
            )
            for h in hits
        ],
    )
