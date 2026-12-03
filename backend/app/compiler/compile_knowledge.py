"""Deterministic Knowledge Lake -> SQLite Compiler & FTS5 Indexer."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, delete, select, text
from sqlalchemy.orm import Session

from backend.app.core.database import init_database, make_session_factory
from backend.app.models.catalog import (
    BusinessFunction,
    CompileMetadata,
    Industry,
    Sector,
    UseCase,
    UseCaseVersion,
)
from backend.app.models.ecosystem import (
    Algorithm,
    ArchitecturePattern,
    DatasetResource,
    RepositoryResource,
    Technology,
)
from scripts.validate_knowledge import (
    load_yaml,
    parse_markdown_front_matter,
    validate_repository,
)


@dataclass(frozen=True)
class CompileReport:
    compile_hash: str
    industries: int
    sectors: int
    business_functions: int
    use_cases: int
    versions_created: int


def _stable_hash(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _rebuild_fts_index(db: Session) -> None:
    if db.bind is None or db.bind.dialect.name != "sqlite":
        return

    db.execute(text("DELETE FROM search_index;"))

    for ind in db.scalars(select(Industry)).all():
        db.execute(
            text(
                "INSERT INTO search_index (entity_type, entity_id, title, summary, keywords, body, editorial_status) "
                "VALUES (:t, :id, :title, :summary, :kw, :body, 'ready')"
            ),
            {
                "t": "industry",
                "id": ind.id,
                "title": ind.name,
                "summary": ind.summary,
                "kw": f"{ind.id} {ind.buyer} {ind.default_sensitivity}",
                "body": ind.liability_statement,
            },
        )

    for sec in db.scalars(select(Sector)).all():
        db.execute(
            text(
                "INSERT INTO search_index (entity_type, entity_id, title, summary, keywords, body, editorial_status) "
                "VALUES (:t, :id, :title, :summary, :kw, :body, 'ready')"
            ),
            {
                "t": "sector",
                "id": sec.id,
                "title": sec.name,
                "summary": sec.first_job,
                "kw": f"{sec.id} {sec.industry_id} {sec.default_pattern} {sec.sensitivity}",
                "body": f"{sec.system_of_record} {sec.week_one_boundary}",
            },
        )

    for uc in db.scalars(select(UseCase)).all():
        kw_parts = [
            uc.id,
            uc.primary_industry_id,
            uc.primary_sector_id,
            uc.primary_pattern,
            uc.difficulty,
            uc.sensitivity,
            uc.job_json.get("trigger", ""),
            *uc.business_functions_json,
            *uc.technologies_json,
            *uc.algorithms_json,
        ]
        db.execute(
            text(
                "INSERT INTO search_index (entity_type, entity_id, title, summary, keywords, body, editorial_status) "
                "VALUES (:t, :id, :title, :summary, :kw, :body, :status)"
            ),
            {
                "t": "use_case",
                "id": uc.id,
                "title": uc.title,
                "summary": uc.summary,
                "kw": " ".join(str(p) for p in kw_parts),
                "body": uc.markdown_body,
                "status": uc.editorial_status,
            },
        )

    for algo in db.scalars(select(Algorithm)).all():
        db.execute(
            text(
                "INSERT INTO search_index (entity_type, entity_id, title, summary, keywords, body, editorial_status) "
                "VALUES ('algorithm', :id, :title, :summary, :kw, :body, 'ready')"
            ),
            {
                "id": algo.id,
                "title": algo.name,
                "summary": algo.purpose,
                "kw": f"{algo.technology_id} {algo.problem_category}",
                "body": algo.working_principle,
            },
        )

    for pat in db.scalars(select(ArchitecturePattern)).all():
        db.execute(
            text(
                "INSERT INTO search_index (entity_type, entity_id, title, summary, keywords, body, editorial_status) "
                "VALUES ('pattern', :id, :title, :summary, :kw, :body, 'ready')"
            ),
            {
                "id": pat.id,
                "title": pat.name,
                "summary": pat.summary,
                "kw": f"{pat.category} {pat.agent_topology_slug or ''}",
                "body": " ".join(pat.components_json),
            },
        )

    for repo in db.scalars(select(RepositoryResource)).all():
        db.execute(
            text(
                "INSERT INTO search_index (entity_type, entity_id, title, summary, keywords, body, editorial_status) "
                "VALUES ('repository', :id, :title, :summary, :kw, :body, 'ready')"
            ),
            {
                "id": repo.id,
                "title": f"{repo.owner}/{repo.name}",
                "summary": repo.description,
                "kw": " ".join([repo.license, repo.verification_level, *repo.frameworks_json]),
                "body": repo.security_notes,
            },
        )

    for ds in db.scalars(select(DatasetResource)).all():
        db.execute(
            text(
                "INSERT INTO search_index (entity_type, entity_id, title, summary, keywords, body, editorial_status) "
                "VALUES ('dataset', :id, :title, :summary, :kw, :body, 'ready')"
            ),
            {
                "id": ds.id,
                "title": ds.name,
                "summary": f"{ds.source_platform} ({ds.format}) — {ds.size_label}",
                "kw": " ".join([ds.license, *ds.industries_json]),
                "body": f"{ds.privacy_notes} {ds.synthetic_alternative}",
            },
        )


def compile_knowledge(engine: Engine, knowledge_dir: Path) -> CompileReport:
    """Validate and idempotently compile Git-first knowledge files into SQLite."""
    errors = validate_repository(knowledge_dir)
    if errors:
        joined = "\n".join(str(e) for e in errors)
        raise ValueError(f"Knowledge validation failed prior to compile:\n{joined}")

    init_database(engine)
    session_factory = make_session_factory(engine)
    now = datetime.now(UTC)
    versions_created = 0

    ind_yaml = load_yaml(knowledge_dir / "taxonomy" / "industries.yaml")
    sec_yaml = load_yaml(knowledge_dir / "taxonomy" / "sectors.yaml")
    fn_yaml = load_yaml(knowledge_dir / "taxonomy" / "business-functions.yaml")

    use_case_files = sorted((knowledge_dir / "use-cases").glob("*.md"))
    parsed_use_cases: list[tuple[Path, dict[str, Any], str]] = [
        (p, *parse_markdown_front_matter(p)) for p in use_case_files
    ]

    all_hashes: list[str] = []

    with session_factory() as db:
        # 1. Upsert industries
        active_ind_ids: set[str] = set()
        for item in ind_yaml["industries"]:
            h = _stable_hash(item)
            all_hashes.append(h)
            active_ind_ids.add(item["id"])
            existing = db.get(Industry, item["id"])
            if existing is None:
                db.add(
                    Industry(
                        id=item["id"],
                        name=item["name"],
                        summary=item["summary"],
                        buyer=item["buyer"],
                        default_sensitivity=item["default_sensitivity"],
                        liability_statement=item["liability_statement"],
                        regulations_json=item.get("regulations", []),
                        isic_code=item.get("isic_code"),
                        naics_code=item.get("naics_code"),
                        nic_code=item.get("nic_code"),
                        content_hash=h,
                        updated_at=now,
                    )
                )
            elif existing.content_hash != h:
                existing.name = item["name"]
                existing.summary = item["summary"]
                existing.buyer = item["buyer"]
                existing.default_sensitivity = item["default_sensitivity"]
                existing.liability_statement = item["liability_statement"]
                existing.regulations_json = item.get("regulations", [])
                existing.content_hash = h
                existing.updated_at = now

        # 2. Upsert sectors
        active_sec_ids: set[str] = set()
        for item in sec_yaml["sectors"]:
            h = _stable_hash(item)
            all_hashes.append(h)
            active_sec_ids.add(item["id"])
            existing = db.get(Sector, item["id"])
            if existing is None:
                db.add(
                    Sector(
                        id=item["id"],
                        industry_id=item["industry_id"],
                        name=item["name"],
                        buyer=item["buyer"],
                        system_of_record=item["system_of_record"],
                        sensitivity=item["sensitivity"],
                        first_job=item["first_job"],
                        default_pattern=item["default_pattern"],
                        week_one_boundary=item["week_one_boundary"],
                        content_hash=h,
                        updated_at=now,
                    )
                )
            elif existing.content_hash != h:
                existing.industry_id = item["industry_id"]
                existing.name = item["name"]
                existing.buyer = item["buyer"]
                existing.system_of_record = item["system_of_record"]
                existing.sensitivity = item["sensitivity"]
                existing.first_job = item["first_job"]
                existing.default_pattern = item["default_pattern"]
                existing.week_one_boundary = item["week_one_boundary"]
                existing.content_hash = h
                existing.updated_at = now

        # 3. Upsert business functions
        active_fn_ids: set[str] = set()
        for item in fn_yaml["business_functions"]:
            h = _stable_hash(item)
            all_hashes.append(h)
            active_fn_ids.add(item["id"])
            existing = db.get(BusinessFunction, item["id"])
            if existing is None:
                db.add(
                    BusinessFunction(
                        id=item["id"],
                        name=item["name"],
                        description=item["description"],
                        ai_opportunities_json=item["ai_opportunities"],
                        content_hash=h,
                        updated_at=now,
                    )
                )
            elif existing.content_hash != h:
                existing.name = item["name"]
                existing.description = item["description"]
                existing.ai_opportunities_json = item["ai_opportunities"]
                existing.content_hash = h
                existing.updated_at = now

        db.flush()

        # 4. Upsert use cases + snapshot version on change
        active_uc_ids: set[str] = set()
        for path, fm, body in parsed_use_cases:
            h = _stable_hash({"fm": fm, "body": body})
            all_hashes.append(h)
            uc_id = fm["id"]
            active_uc_ids.add(uc_id)
            existing = db.get(UseCase, uc_id)
            rel_path = str(path.relative_to(knowledge_dir))

            if existing is None:
                uc = UseCase(
                    id=uc_id,
                    title=fm["title"],
                    summary=fm["summary"],
                    version=str(fm.get("version", "1.0")),
                    primary_industry_id=fm["industry"],
                    primary_sector_id=fm["sector"],
                    primary_pattern=fm["patterns"][0],
                    editorial_status=fm["status"],
                    completeness_tier=fm["completeness_tier"],
                    verification_level=fm["verification_level"],
                    provenance_status=fm["provenance_status"],
                    difficulty=fm["difficulty"],
                    sensitivity=fm["sensitivity"],
                    supersedes_id=fm.get("supersedes"),
                    secondary_industries_json=fm.get("secondary_industries", []),
                    business_functions_json=fm.get("business_functions", []),
                    technologies_json=fm.get("technologies", []),
                    algorithms_json=fm.get("algorithms", []),
                    patterns_json=fm["patterns"],
                    frameworks_json=fm["frameworks"],
                    actors_json=fm["actors"],
                    job_json=fm["job"],
                    ai_assessment_json=fm["ai_assessment"],
                    boundary_json=fm["boundary"],
                    topology_json=fm["topology"],
                    data_contract_json=fm["data"],
                    state_contract_json=fm["state"],
                    controls_json=fm["controls"],
                    evaluation_spec_json=fm["evaluation"],
                    stack_json=fm["stack"],
                    references_json=fm.get("references", []),
                    week_one_json=fm["week_one"],
                    related_json=fm.get("related", []),
                    markdown_body=body.strip(),
                    source_file_path=rel_path,
                    content_hash=h,
                    updated_at=now,
                )
                db.add(uc)
                db.flush()
                db.add(
                    UseCaseVersion(
                        use_case_id=uc_id,
                        version_label=uc.version,
                        content_hash=h,
                        snapshot_json=fm,
                        created_at=now,
                    )
                )
                versions_created += 1
            elif existing.content_hash != h:
                existing.title = fm["title"]
                existing.summary = fm["summary"]
                existing.version = str(fm.get("version", "1.0"))
                existing.primary_industry_id = fm["industry"]
                existing.primary_sector_id = fm["sector"]
                existing.primary_pattern = fm["patterns"][0]
                existing.editorial_status = fm["status"]
                existing.completeness_tier = fm["completeness_tier"]
                existing.verification_level = fm["verification_level"]
                existing.provenance_status = fm["provenance_status"]
                existing.difficulty = fm["difficulty"]
                existing.sensitivity = fm["sensitivity"]
                existing.supersedes_id = fm.get("supersedes")
                existing.secondary_industries_json = fm.get("secondary_industries", [])
                existing.business_functions_json = fm.get("business_functions", [])
                existing.technologies_json = fm.get("technologies", [])
                existing.algorithms_json = fm.get("algorithms", [])
                existing.patterns_json = fm["patterns"]
                existing.frameworks_json = fm["frameworks"]
                existing.actors_json = fm["actors"]
                existing.job_json = fm["job"]
                existing.ai_assessment_json = fm["ai_assessment"]
                existing.boundary_json = fm["boundary"]
                existing.topology_json = fm["topology"]
                existing.data_contract_json = fm["data"]
                existing.state_contract_json = fm["state"]
                existing.controls_json = fm["controls"]
                existing.evaluation_spec_json = fm["evaluation"]
                existing.stack_json = fm["stack"]
                existing.references_json = fm.get("references", [])
                existing.week_one_json = fm["week_one"]
                existing.related_json = fm.get("related", [])
                existing.markdown_body = body.strip()
                existing.source_file_path = rel_path
                existing.content_hash = h
                existing.updated_at = now
                db.add(
                    UseCaseVersion(
                        use_case_id=uc_id,
                        version_label=existing.version,
                        content_hash=h,
                        snapshot_json=fm,
                        created_at=now,
                    )
                )
                versions_created += 1

        # Remove orphaned compiled rows not present in Git knowledge lake
        db.execute(delete(UseCase).where(UseCase.id.not_in(active_uc_ids)))
        db.execute(delete(Sector).where(Sector.id.not_in(active_sec_ids)))
        db.execute(delete(Industry).where(Industry.id.not_in(active_ind_ids)))
        db.execute(delete(BusinessFunction).where(BusinessFunction.id.not_in(active_fn_ids)))

        # 5. Compile optional ecosystem YAML files (technologies, architectures, repos, datasets)
        eco_dir = knowledge_dir / "ecosystem"
        if (eco_dir / "technologies.yaml").exists():
            tech_yaml = load_yaml(eco_dir / "technologies.yaml")
            tech_ids: set[str] = set()
            for t in tech_yaml.get("technologies", []):
                h = _stable_hash(t)
                all_hashes.append(h)
                tech_ids.add(t["id"])
                db.merge(
                    Technology(
                        id=t["id"],
                        name=t["name"],
                        category_order=int(t["category_order"]),
                        summary=t["summary"],
                        capabilities_json=t.get("capabilities", []),
                        content_hash=h,
                    )
                )
            db.flush()
            algo_ids: set[str] = set()
            for a in tech_yaml.get("algorithms", []):
                h = _stable_hash(a)
                all_hashes.append(h)
                algo_ids.add(a["id"])
                db.merge(
                    Algorithm(
                        id=a["id"],
                        technology_id=a["technology_id"],
                        name=a["name"],
                        problem_category=a["problem_category"],
                        purpose=a["purpose"],
                        prerequisites_json=a.get("prerequisites", []),
                        working_principle=a["working_principle"],
                        limitations_json=a.get("limitations", []),
                        metrics_json=a.get("metrics", []),
                        content_hash=h,
                    )
                )
            db.execute(delete(Algorithm).where(Algorithm.id.not_in(algo_ids)))
            db.execute(delete(Technology).where(Technology.id.not_in(tech_ids)))

        if (eco_dir / "architectures.yaml").exists():
            arch_yaml = load_yaml(eco_dir / "architectures.yaml")
            pat_ids: set[str] = set()
            for p in arch_yaml.get("patterns", []):
                h = _stable_hash(p)
                all_hashes.append(h)
                pat_ids.add(p["id"])
                db.merge(
                    ArchitecturePattern(
                        id=p["id"],
                        name=p["name"],
                        category=p["category"],
                        agent_topology_slug=p.get("agent_topology_slug"),
                        summary=p["summary"],
                        components_json=p.get("components", []),
                        advantages_json=p.get("advantages", []),
                        disadvantages_json=p.get("disadvantages", []),
                        failure_modes_json=p.get("failure_modes", []),
                        cost_profile=p["cost_profile"],
                        content_hash=h,
                    )
                )
            db.execute(delete(ArchitecturePattern).where(ArchitecturePattern.id.not_in(pat_ids)))

        if (eco_dir / "repositories.yaml").exists():
            repo_yaml = load_yaml(eco_dir / "repositories.yaml")
            repo_ids: set[str] = set()
            for r in repo_yaml.get("repositories", []):
                h = _stable_hash(r)
                all_hashes.append(h)
                repo_ids.add(r["id"])
                db.merge(
                    RepositoryResource(
                        id=r["id"],
                        name=r["name"],
                        owner=r["owner"],
                        url=r["url"],
                        description=r["description"],
                        languages_json=r.get("languages", []),
                        frameworks_json=r.get("frameworks", []),
                        license=r["license"],
                        verification_level=r["verification_level"],
                        provenance_status=r["provenance_status"],
                        requires_paid_api=bool(r.get("requires_paid_api", False)),
                        security_notes=r["security_notes"],
                        content_hash=h,
                    )
                )
            db.execute(delete(RepositoryResource).where(RepositoryResource.id.not_in(repo_ids)))

        if (eco_dir / "datasets.yaml").exists():
            ds_yaml = load_yaml(eco_dir / "datasets.yaml")
            ds_ids: set[str] = set()
            for d in ds_yaml.get("datasets", []):
                h = _stable_hash(d)
                all_hashes.append(h)
                ds_ids.add(d["id"])
                db.merge(
                    DatasetResource(
                        id=d["id"],
                        name=d["name"],
                        source_platform=d["source_platform"],
                        url=d["url"],
                        format=d["format"],
                        size_label=d["size_label"],
                        license=d["license"],
                        access_restrictions=d["access_restrictions"],
                        privacy_notes=d["privacy_notes"],
                        synthetic_alternative=d["synthetic_alternative"],
                        industries_json=d.get("industries", []),
                        verification_level=d["verification_level"],
                        content_hash=h,
                    )
                )
            db.execute(delete(DatasetResource).where(DatasetResource.id.not_in(ds_ids)))

        compile_hash = _stable_hash(all_hashes)
        meta = db.get(CompileMetadata, "singleton")
        if meta is None:
            meta = CompileMetadata(
                id="singleton",
                compile_hash=compile_hash,
                industries_count=len(active_ind_ids),
                sectors_count=len(active_sec_ids),
                functions_count=len(active_fn_ids),
                use_cases_count=len(active_uc_ids),
                compiled_at=now,
            )
            db.add(meta)
        else:
            meta.compile_hash = compile_hash
            meta.industries_count = len(active_ind_ids)
            meta.sectors_count = len(active_sec_ids)
            meta.functions_count = len(active_fn_ids)
            meta.use_cases_count = len(active_uc_ids)
            meta.compiled_at = now

        db.flush()
        _rebuild_fts_index(db)
        db.commit()

    return CompileReport(
        compile_hash=compile_hash,
        industries=len(active_ind_ids),
        sectors=len(active_sec_ids),
        business_functions=len(active_fn_ids),
        use_cases=len(active_uc_ids),
        versions_created=versions_created,
    )
