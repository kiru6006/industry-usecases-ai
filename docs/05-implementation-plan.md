# 05 — Phased Implementation Plan, ADRs & Content Strategy

> **Default Stack:** React 19 (TS, Vite, Tailwind, shadcn/ui) · Python 3.12 (FastAPI, SQLAlchemy 2.0, Pydantic v2) · SQLite (WAL + FTS5 default)
> **Companion Specs:** [01-product-spec-and-prd.md](01-product-spec-and-prd.md) · [02-industry-taxonomy.md](02-industry-taxonomy.md) · [03-system-architecture-and-stack.md](03-system-architecture-and-stack.md) · [04-security-governance-and-devops.md](04-security-governance-and-devops.md)

---

## 1. Architecture Decision Records (ADRs)

| ADR | Decision | Rationale |
|---|---|---|
| **ADR-001** | **Modular Monolith (FastAPI + React 19 SPA)** | Avoids distributed systems overhead while enforcing strict domain module boundaries. |
| **ADR-002** | **Git-First Knowledge Lake + Deterministic Compiler** | Preserves PR-reviewable Markdown/YAML dossiers while enabling relational multi-hop discovery and FTS5 search. |
| **ADR-003** | **SQLite WAL + FTS5 Default (PostgreSQL Scale-Up Path)** | Zero-container local startup; portable SQLAlchemy 2.0 + `SearchBackend` protocol enables seamless Postgres+pgvector upgrade. |
| **ADR-004** | **Deterministic Core, Optional LLM Enrichment** | Suitability matrix, feasibility calculator, policy validator, and `DOC-01..DOC-14` templates run with zero paid API keys. |
| **ADR-005** | **Policy-as-Code Safety Engine** | All 10 `SPEC` invariants + 10 industry domain rules run identically in CI and Admin Review APIs. |

---

## 2. Eight Incremental, Testable Implementation Phases

Do not advance to the next phase until the current phase's automated tests and Exit Gate pass.

### Phase 0 — Schema Hardening, Taxonomy YAML & Policy Validator (Week 1)
- **Deliverables**:
  - Machine-readable JSON Schema Draft 2020-12 files in `knowledge/schemas/` (replacing pseudo-YAML).
  - Canonical `knowledge/taxonomy/{industries,sectors,business-functions}.yaml` (30 industries, 61+ sectors, 18 functions).
  - `scripts/validate_knowledge.py` enforcing JSON Schema + 10 `SPEC` invariants + 10 domain safety rules + URL canonicalization.
  - 3 Golden `ready` Dossiers (`customer-support-resolve-or-escalate`, `clinical-discharge-followup-brief`, `cyber-vulnerability-prioritization`) + `.github/workflows/ci-knowledge.yml`.
- **Exit Gate**: Validator passes on all taxonomy + 3 golden dossiers; negative Pytest suite proves every single rule fails loudly on intentional violations.

### Phase 1 — FastAPI Modular Monolith, SQLite Schema & Knowledge Compiler (Weeks 1–2)
- **Deliverables**:
  - `backend/` scaffold (`pyproject.toml`, SQLAlchemy 2.0 ORM, Alembic migrations, SQLite WAL/FK pragmas).
  - `backend/app/compiler/` (idempotent SHA-256 hash compiler + `use_case_versions` snapshots + FTS5 indexer).
  - Read-only Catalog REST APIs (`/health`, `/industries`, `/sectors`, `/business-functions`, `/processes`, `/use-cases`, `/use-cases/compare`, `/search`) + RFC 7807 errors + `AUTH_MODE=local`.
- **Exit Gate**: Fresh `alembic upgrade head && compile_knowledge.py` is idempotent; Pytest ≥85% coverage; P95 local read latency <100 ms.

### Phase 2 — React 19 Shell, Industry Explorer & Use-Case Library — P0 MVP (Weeks 2–4)
- **Deliverables**:
  - `frontend/` scaffold (React 19, TS, Vite, Tailwind, shadcn/ui, TanStack Query, Zustand, `openapi-typescript` client).
  - App Shell (collapsible sidebar, mobile drawer, `Cmd+K` global search, breadcrumbs, theme toggle).
  - Home (5-question layout), Industry Explorer (12 sections), Business Process Explorer, Use-Case Library (URL-synced filters + Compare View), **12-Tab Use-Case Detail Page** with Mermaid diagrams and Markdown/JSON export, `/start`.
  - **Content Wave 0**: 12 flagship `dossier`-tier use cases covering all 8 agent patterns + ML/Optimization/No-AI baselines.
- **Exit Gate**: Full discovery flow works with `LLM_PROVIDER=none`; Vitest + Playwright E2E pass on desktop & mobile; Lighthouse A11y ≥95.

### Phase 3 — Knowledge Ecosystem Libraries & Sandboxed Ingestion Pipeline (Weeks 4–5)
- **Deliverables**:
  - Technology & Algorithm Explorer (`/technologies`, `/algorithms/:slug`), Architecture Pattern Library (`/architectures` with React Flow/Mermaid), GitHub Repository Intelligence (`/repositories`, L0–L4 badges), Dataset Explorer (`/datasets`), Framework Explorer (`/frameworks`).
  - `backend/app/ingestion/`: GitHub API client, deterministic untrusted-content parser, deduplicator, `scripts/check_links.py`, optional LLM draft extractor staging exclusively to `review_queue_items`.
  - Knowledge Admin UI (`/admin`) with diff review, Policy Validator button, approve/reject workflow, and `audit_logs`.
- **Exit Gate**: Ingesting sample entries from the 3 reference repos populates `review_queue_items` with canonical URLs and zero auto-publish; re-ingestion deduplicates cleanly.

### Phase 4 — AI Opportunity Finder, Suitability Matrix & Feasibility Engine (Weeks 5–6)
- **Deliverables**:
  - Deterministic AI Necessity Matrix (`POST /api/v1/ai/assess`) explicitly capable of recommending **No AI** (Rule Engine / SQL / RPA).
  - Configurable 6-dimension Feasibility Calculator (`POST /api/v1/ai/feasibility`) with independent regulatory hard-gates.
  - Optional SSE-streamed LLM problem decomposer (Ollama/cloud) with `AbortController` cancellation.
  - Frontend `/finder` wizard + Recharts breakdown + one-click handoff to Workspace.
- **Exit Gate**: Deterministic tests confirm No-AI recommendations and regulatory hard-gates; works 100% with `LLM_PROVIDER=none` and streams cleanly with mock/Ollama provider.

### Phase 5 — Engineering Workspace & `DOC-01..DOC-14` Spec Generator (Weeks 6–7)
- **Deliverables**:
  - Project CRUD + deterministic template generator hydrating all 14 documents (`DOC-01..DOC-14`) from linked dossiers, taxonomy, and domain safety rules.
  - Optional per-document LLM enrichment with explicit `ai_generated` vs `human_edited` tracking.
  - AI Coding Assistant Context Kit & Prototype Scaffold exporter (`ZIP` containing `DOC-01..DOC-14`, `CLAUDE.md`, `AGENTS.md`, `metadata.yaml`, `.env.example`, `eval_harness.py` stub).
  - Frontend `/workspace/:projectId` split-pane Markdown editor, task tracker, and export controls.
- **Exit Gate**: Generating all 14 docs completes deterministically in <2s; industry safety rules automatically propagate into `DOC-09` and `DOC-13`.

### Phase 6 — AI Evaluation Lab, Learning Roadmaps, Research & Governance Center (Weeks 7–8)
- **Deliverables**:
  - AI Evaluation Lab (`/evaluation`): golden-set editor, 8-layer metric templates, experiment tracker (`real|simulated`), Recharts baseline comparison, automatic **BLOCKED** gate when `failure_that_blocks_demo` triggers.
  - Learning Roadmaps (`/learning`): 8 layers + 9 role paths linked to live catalog projects.
  - Research Library (`/research`) & Security/Governance Center (`/governance`).
- **Exit Gate**: Blocking failure test prevents deployment approval; 0 broken use-case links across all 9 role paths.

### Phase 7 — Production Hardening, Full Verification & Deployment (Weeks 9–10)
- **Deliverables**:
  - Optional PostgreSQL 16 + `pgvector` hybrid search verification, OIDC RBAC + tenant isolation tests, OpenTelemetry/Langfuse hooks.
  - Full Playwright E2E + `axe-core` WCAG 2.2 AA audit (0 critical/serious issues), security scans (`bandit`, `pip-audit`, `npm audit`, Trivy), load test (P95 read <500 ms, search <1 s on 500+ entries), verified SQLite hot backup/restore log.
  - Production `docker-compose.yml` + GitHub Actions workflows.
- **Exit Gate**: All CI workflows green, 0 unresolved critical/high security findings, release verification report committed.

---

## 3. Content Seeding Waves

| Wave | Milestone | Target Volume | Quality Bar |
|---|---|---|---|
| **Wave 0** | End of Phase 2 | 30 industries, 61+ sectors, 18 functions, **12 `dossier`-tier use cases**, 18 patterns, 12 tech categories, 15 algorithms, 20 repos, 20 datasets | 100% `ready`, passes all 10 SPEC + 10 domain rules, 0 dead links |
| **Wave 1** | End of Phase 7 | **50 deep `blueprint`/`dossier` use cases**, 50+ algorithms, 100+ repos (`L1`–`L2`), 100+ datasets, 15 learning paths | Human expert reviewed (`source_verified` / `expert_reviewed`) |
| **Wave 2** | Post-v1 | **500+ `discovery`-tier entries** via human-gated ingestion + community PRs | Clearly badged `discovery` (`L0`–`L1`) until promoted |

---

## 4. Risk Register

| Risk | Mitigation |
|---|---|
| Scope explosion across 16 modules | Strict 8-phase gating; P0 discovery MVP ships at Phase 2. |
| Shallow AI-generated content | Completeness tier badges (`discovery` vs `blueprint` vs `dossier`), Policy Validator, zero auto-publish. |
| Prompt injection via GitHub repos | Deterministic parsing first; `<untrusted_source>` delimiters; Pydantic structured outputs; `rehype-sanitize`. |
| Dead external links | Automated `check_links.py` in CI + weekly APScheduler freshness check flagging `outdated`. |
| SQLite concurrency bottlenecks | WAL mode + `busy_timeout=5000` + single-writer Uvicorn worker; clean Postgres upgrade path via Alembic. |
