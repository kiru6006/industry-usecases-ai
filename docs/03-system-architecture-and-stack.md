# 03 — System Architecture, Stack & API Specification

> **Default Tech Stack:** React 19 (TypeScript, Vite, Tailwind CSS, shadcn/ui) · Python 3.12 (FastAPI, SQLAlchemy 2.0, Pydantic v2) · SQLite (WAL + FTS5 default; PostgreSQL 16 + pgvector optional scale-up)
> **Architecture Style:** Dual-Plane CQRS Modular Monolith (Git-First Knowledge Lake + Compiled Relational Query & Workspace Engine)

---

## 1. High-Level System Architecture

```mermaid
flowchart TD
    subgraph P1["Plane 1: Git-First Knowledge Lake (Authoritative Content)"]
        KFiles["knowledge/ (YAML + Markdown Dossiers)"]
        Schemas["knowledge/schemas/ (JSON Schema 2020-12)"]
        CIVal["CI Policy & Invariant Validator"]
        KFiles --> CIVal
        Schemas --> CIVal
    end

    subgraph P2["Plane 2: Python / FastAPI Modular Monolith"]
        Compiler["Deterministic Knowledge Compiler"]
        API["REST + SSE Layer (/api/v1/*)"]
        Modules["Domain Modules: catalog, finder, workspace, evaluation, learning, governance, ingestion"]
        Search["SearchBackend (SQLite FTS5 default | Postgres FTS/pgvector)"]
        LLM["Provider-Independent LLM Adapter (none | ollama | cloud)"]
        DB[("SQLite 3.45+ WAL (Default)")]

        Compiler --> DB
        API --> Modules
        Modules --> DB
        Modules --> Search
        Modules --> LLM
    end

    subgraph P3["Plane 3: React 19 SPA (Vite + Tailwind + shadcn/ui)"]
        Shell["Collapsible Sidebar, Mobile Drawer, Cmd+K Search"]
        Views["16 Modules + 12-Tab Use-Case Detail + Workspace Editor"]
        Shell --> Views
        Views --> API
    end

    KFiles --> Compiler
```

---

## 2. Frontend Architecture (React 19 + TypeScript + Vite + Tailwind + shadcn/ui)

- **Core Libraries**: React 19, TypeScript 5 (strict), Vite 6, Tailwind CSS 4, shadcn/ui (Radix UI), TanStack Query v5, Zustand v5, React Router v7, Mermaid, React Flow (`@xyflow/react`), Recharts, `react-markdown` + `rehype-sanitize`.
- **UX Standards**: Light-first compact engineering UI (optional dark mode), WCAG 2.2 AA, zero oversized decorative cards, URL-synced filter state (`useSearchParams`), route-level `React.lazy()` code splitting, virtualized tables (`@tanstack/react-virtual`) for 500+ rows.
- **API Typing**: Auto-generated directly from FastAPI `/openapi.json` via `openapi-typescript` (`src/types/api.generated.ts`).
- **Route Map**: `/` (Home), `/industries`, `/industries/:slug`, `/processes`, `/use-cases`, `/use-cases/:id` (12-tab view), `/use-cases/compare`, `/finder`, `/technologies`, `/algorithms/:slug`, `/architectures`, `/architectures/:slug`, `/repositories`, `/datasets`, `/frameworks`, `/research`, `/workspace`, `/workspace/:projectId`, `/evaluation`, `/learning`, `/governance`, `/admin`, `/start`.
- **Testing**: `tsc --noEmit`, ESLint, Vitest + React Testing Library, Playwright E2E (desktop `1440×900` + mobile `390×844`) + `@axe-core/playwright`.

---

## 3. Backend Architecture (Python 3.12 + FastAPI Modular Monolith)

- **Core Libraries**: FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, `httpx`, `jsonschema`, `PyYAML`, `APScheduler`, `slowapi`, `structlog`, Pytest, Ruff, Mypy.
- **Module Boundaries (`backend/app/`)**:
  - `core/`: `pydantic-settings`, SQLite WAL engine factory, `AUTH_MODE=local|oidc`, RFC 7807 error handlers, `structlog`, rate limiter.
  - `compiler/`: Parses `knowledge/` YAML + Markdown front matter, validates schemas, computes SHA-256 hashes, idempotently upserts SQLite + FTS5 index, snapshots `use_case_versions`.
  - `governance/`: Executable Policy-as-Code validator (10 `SPEC` rules + 10 domain rules), review queue state machine, append-only `audit_logs`.
  - `search/`: `SearchBackend` protocol (`SQLiteFTS5SearchBackend` default; `PostgresHybridSearchBackend` optional).
  - `modules/catalog/`: Faceted discovery APIs (hides `draft` by default).
  - `modules/finder/`: Deterministic AI Necessity Matrix ("No-AI" capable) + 6-dimension Feasibility Calculator with independent regulatory hard-gates.
  - `modules/workspace/`: Project CRUD, deterministic `DOC-01..DOC-14` template generator, AI Coding Assistant Kit exporter (`CLAUDE.md`, `AGENTS.md`, `metadata.yaml` ZIP).
  - `modules/evaluation/`: Golden sets, 8-layer experiment tracker, `real|simulated` enforcement, `failure_that_blocks_demo` release gate.
  - `modules/learning/`: 8-layer & 9-role roadmaps linked to live catalog use cases.
  - `ingestion/`: GitHub API collector (ETag + backoff), deterministic parser, URL canonicalizer/liveness checker, deduplicator — stages exclusively to `review_queue_items`.
  - `ai/`: Unified `LLMProvider` (`DisabledProvider` default, `OllamaProvider`, cloud providers) with `<untrusted_source>` delimiters, token budgets, timeouts, SSE streaming. Use `LangGraph` only when stateful multi-step branching is genuinely required.

---

## 4. Database Schema (SQLite Default + PostgreSQL Scale-Up Path)

### 4.1 SQLite Reliability Pragmas (Applied on Every Connection)
```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA foreign_keys = ON;
PRAGMA busy_timeout = 5000;
PRAGMA cache_size = -64000;
PRAGMA temp_store = MEMORY;
```
Portability rules: `String(64)` slug/UUIDv7 PKs, `JSON().with_variant(JSONB, "postgresql")` for nested contracts, UTC ISO-8601 timestamps, `CHECK`-constrained lowercase string enums.

### 4.2 Thirteen Relational Entity Groups
1. **Taxonomy**: `industries` (ISIC/NAICS/NIC, liability), `sectors` (buyer, system_of_record, sensitivity, first_job, week_one_boundary), `domains`.
2. **Business Knowledge**: `business_functions`, `business_processes`, `stakeholders`, `business_problems`.
3. **Use Cases**: `use_cases` (indexed classification, `completeness_tier`, `editorial_status`, `verification_level`, `provenance_status`, `supersedes_id`, JSON contracts, `markdown_body`, `content_hash`) + `use_case_versions`.
4. **AI Knowledge**: `technologies` (12 categories), `algorithms`, `frameworks`.
5. **Architecture**: `architecture_patterns` (18 patterns; `agent_topology_slug` maps 8 canonical agent topologies).
6. **External Resources**: `repositories` (L0–L4, license, cost/security flags, `is_link_healthy`), `datasets`, `research_papers`.
7. **Many-to-Many Junctions**: `use_case_industries`, `use_case_functions`, `use_case_technologies`, `use_case_algorithms`, `use_case_patterns`, `use_case_frameworks`, `use_case_resources`, `use_case_related`.
8. **Opportunity Assessments**: `opportunity_assessments` (inputs, `is_ai_recommended`, dimension scores, weights, regulatory hard-gates).
9. **Workspace**: `projects`, `project_documents` (`DOC-01..DOC-14`, provenance, version), `project_tasks`.
10. **Evaluation Lab**: `evaluation_cases`, `evaluation_experiments` (`execution_type: real|simulated`, `blocking_failure_occurred`, `deployment_decision`), `evaluation_results` (8 layers).
11. **Learning**: `learning_paths` (`layer|role`), `learning_modules`.
12. **Users**: `users` (`local|oidc`, RBAC role, `tenant_id`), `bookmarks`.
13. **Governance**: `ingestion_jobs`, `review_queue_items`, `audit_logs` (append-only).

### 4.3 SQLite FTS5 Unified Search Virtual Table
```sql
CREATE VIRTUAL TABLE search_index USING fts5(
    entity_type UNINDEXED, entity_id UNINDEXED,
    title, summary, keywords, body, editorial_status UNINDEXED,
    tokenize = 'porter unicode61 remove_diacritics 2'
);
```

---

## 5. REST & Streaming API Contract (`/api/v1`)

- **Conventions**: Paginated `{items, total, limit, offset}`, RFC 7807 Problem Details errors, weak `ETag` on compiled catalog reads, `slowapi` rate limits (`120/min` read, `20/min` AI/ingestion), SSE (`text/event-stream`) with `AbortController` cancellation on optional LLM routes.
- **Catalog**: `GET /health`, `/industries`, `/industries/{slug}`, `/sectors`, `/business-functions`, `/processes`, `/use-cases` (multi-facet filters), `/use-cases/{id}`, `/use-cases/compare?ids=...`, `/search?q=...&types=...`.
- **Libraries**: `GET /technologies`, `/algorithms`, `/algorithms/{slug}`, `/architectures`, `/architectures/{slug}`, `/frameworks`, `/repositories`, `/datasets`, `/papers`, `/learning-paths`.
- **Opportunity Finder**: `POST /ai/assess`, `POST /ai/discover`, `POST /ai/feasibility`, `GET /ai/feasibility/weights`.
- **Workspace**: `POST/GET/PATCH /projects`, `/projects/{id}`, `POST /projects/{id}/specifications`, `PUT /projects/{id}/documents/{doc_code}`, `POST/PATCH /projects/{id}/tasks`, `GET /projects/{id}/export?format=zip|markdown|json|coding-kit`.
- **Evaluation & Bookmarks**: `GET/POST /evaluations/cases`, `GET/POST /evaluations/experiments`, `GET/POST/DELETE /bookmarks`.
- **Governance (`reviewer`/`admin`)**: `POST /admin/validate`, `POST /admin/compile`, `POST /admin/ingestion`, `GET /admin/reviews`, `POST /admin/reviews/{id}/decision`, `GET /admin/audit-logs`.

---

## 6. Target Monorepo Layout

```text
industry-agent-studio/
├── docs/                   # 01..05 flat numbered specifications
├── templates/              # use-case.md, use-case.schema.yaml
├── knowledge/              # Git-first schemas/, taxonomy/, use-cases/, technologies/, architectures/,
│                           # frameworks/, repositories/, datasets/, research-papers/, learning-paths/
├── backend/                # FastAPI modular monolith + alembic/ + tests/
├── frontend/               # React 19 + TS + Vite + Tailwind + shadcn/ui + tests/
├── prototypes/             # Optional runnable week-one reference agents
├── scripts/                # validate_knowledge.py, compile_knowledge.py, check_links.py
├── .github/workflows/      # ci-knowledge.yml, ci-backend.yml, ci-frontend.yml, ci-e2e.yml
├── docker-compose.yml
└── .env.example
```
