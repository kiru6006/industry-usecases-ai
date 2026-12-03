# Industry Agent Studio / AI UseCase Atlas — Master Architecture & Implementation Plan

> **Document Status:** Architecture RFC & Phased Implementation Blueprint v1.0
> **Repository:** `industry-agent-studio`
> **Default Tech Stack:** React 19 (TypeScript, Vite, Tailwind CSS, shadcn/ui) + Python 3.12 (FastAPI, SQLAlchemy 2.0, Pydantic v2) + SQLite (WAL + FTS5 default; PostgreSQL + pgvector optional scale-up)
> **Scope:** Deep reconciliation of all repository specifications (`README.md`, `docs/SPEC.md`, `docs/TAXONOMY.md`, `docs/ENGINEER-START.md`, `docs/usecase-spec.md`, `docs/usecase-prd0.md`, `templates/use-case.md`, `templates/use-case.schema.yaml`) into a single, production-grade system architecture and executable phased delivery plan.
>
> **Companion Stack Specifications:**
> - Frontend (React/TS/Vite/Tailwind/shadcn/ui): [docs/architecture/FRONTEND_ARCHITECTURE.md](architecture/FRONTEND_ARCHITECTURE.md)
> - Backend (Python/FastAPI Modular Monolith): [docs/architecture/BACKEND_ARCHITECTURE.md](architecture/BACKEND_ARCHITECTURE.md)
> - Database (SQLite WAL + FTS5 Default): [docs/architecture/DATABASE_SCHEMA.md](architecture/DATABASE_SCHEMA.md)
> - REST & SSE API Contract: [docs/api/API_SPECIFICATION.md](api/API_SPECIFICATION.md)
> - Security, Threat Model & AI Governance: [docs/security/SECURITY_AND_GOVERNANCE.md](security/SECURITY_AND_GOVERNANCE.md)
> - Deployment, Local Dev & DevOps: [docs/deployment/DEPLOYMENT_AND_DEVOPS.md](deployment/DEPLOYMENT_AND_DEVOPS.md)

---

## 1. Executive Summary & Architectural Verdict

### 1.1 Repository Audit Inventory

The repository currently contains **specification and template artifacts only** (zero application code, zero seeded use cases, zero CI workflows):

| File | Lines | Role & Current State |
|---|---:|---|
| [README.md](../README.md) | 40 | Positions repo as **Industry Agent Studio**: file-first dossier catalog + static reader. |
| [docs/SPEC.md](SPEC.md) | 248 | v0.1 engineering contract: 10 dossier invariants, 8 agent patterns, 10 domain safety rules, golden-set eval bar, week-one slice contract. |
| [docs/TAXONOMY.md](TAXONOMY.md) | 229 | 20 industries, 61 sectors; each defines buyer, system of record, sensitivity (`public\|internal\|confidential\|regulated`), first job, pattern, and week-one boundary. |
| [docs/ENGINEER-START.md](ENGINEER-START.md) | 105 | Operational sequence for authoring dossiers (`draft → review → ready`) and building runnable week-one prototypes (`metadata.yaml` compatible with `500-AI-Agents-Projects`). |
| [templates/use-case.md](../templates/use-case.md) | 108 | Markdown + YAML front-matter dossier template (9 narrative sections). |
| [templates/use-case.schema.yaml](../templates/use-case.schema.yaml) | 89 | Informal pseudo-YAML schema describing dossier front-matter fields (not yet machine-validatable JSON Schema). |
| [docs/usecase-prd0.md](usecase-prd0.md) | 1,674 | **AI UseCase Atlas** full-stack PRD (§4–§30): 30 industries, 18 cross-industry functions, 12 AI tech categories, 16 modules, modular monolith (React/Vite/TS + FastAPI/SQLAlchemy/SQLite→PostgreSQL + pgvector + Ollama), 14 generated engineering docs (`DOC-01..DOC-14`), GitHub ingestion, Evaluation Lab, Learning Roadmaps. |
| [docs/usecase-spec.md](usecase-spec.md) | 164 | Verbatim duplicate of `usecase-prd0.md` §28 (*Master Development Instruction*). |

### 1.2 The Core Architectural Tension: Track A vs. Track B

Deep analysis reveals **two distinct product architectures** coexisting in this repository:

- **Track A — Industry Agent Studio (`SPEC.md`, `TAXONOMY.md`, `templates/`)**: An opinionated, **Git-first, safety-hardened dossier system** rendered by a zero-backend static web app. Its superpower is **engineering rigor**: every use case has explicit `reads`/`writes`/`human_gates`, `prompt_allowed`/`prompt_forbidden`, `failure_that_blocks_demo`, synthetic-only regulated datasets, and a runnable week-one slice.
- **Track B — AI UseCase Atlas (`usecase-prd0.md`, `usecase-spec.md`)**: A comprehensive **16-module AI Intelligence & Engineering Platform** powered by a FastAPI + PostgreSQL/SQLite modular monolith with relational multi-hop discovery, GitHub ingestion, an AI Opportunity Finder, an Engineering Workspace generating 14 project documents, an 8-layer Evaluation Lab, and Learning Roadmaps. Its superpower is **breadth, multi-directional discovery, and non-AI honesty** (explicitly recommending rules/SQL/traditional ML/optimization when LLMs are inappropriate).

### 1.3 Architectural Verdict: Unified "Git-First Knowledge Lake + Compiled Modular Monolith"

Do **not** discard Track A's rigor to build a shallow database CRUD app, and do **not** discard Track B's interactive engineering platform to build only a static Markdown viewer.

Instead, unify both into a **Dual-Plane CQRS Modular Monolith**:

1. **Plane 1 — Git-First Authoritative Knowledge Lake (`knowledge/`)**:
   - Canonical knowledge (industries, sectors, business functions, use-case dossiers, technologies, algorithms, architecture patterns, datasets, curated repositories, learning paths) lives in **Git-versioned, schema-validated Markdown + YAML/JSON files**.
   - Every contribution passes a strict **CI Validator** enforcing JSON Schema Draft 2020-12 + all 10 `SPEC.md` cross-field invariants + domain safety rules.
   - Knowledge remains 100% decoupled from application code, PR-reviewable, diffable, and portable.
2. **Plane 2 — Compiled Relational Query Engine & Interactive Platform (`backend/` + `frontend/`)**:
   - A deterministic **Knowledge Compiler** ingests `knowledge/` into SQLite (local dev) or PostgreSQL (production) with full-text search (SQLite FTS5 / PostgreSQL `tsvector`) and optional semantic search (`pgvector`).
   - Dynamic operational state (Engineering Workspace projects, generated `DOC-01..DOC-14` drafts, Opportunity Finder assessments, Evaluation Lab experiment runs, GitHub ingestion staging queue, bookmarks, review audit logs) is persisted natively in the relational database.
   - **Zero-Key Local-First Guarantee**: All discovery, rule-based AI suitability assessment, feasibility scoring, template-based specification generation, and evaluation tracking work **without paid LLM API keys**. Optional LLM enrichment plugs in cleanly via a provider-independent adapter (Ollama local or cloud providers).

---

## 2. Deep Gap, Conflict & Defect Analysis

### 2.1 Track A vs. Track B Reconciliation Matrix

| Dimension | Track A (`SPEC.md` / `TAXONOMY.md`) | Track B (`usecase-prd0.md` / `usecase-spec.md`) | Unified Architectural Resolution |
|---|---|---|---|
| **Knowledge Storage** | File-first Markdown + YAML (`content/use-cases/*.md`), no DB. | Relational DB (SQLite dev / PostgreSQL prod) + `knowledge/` dir. | **Git-first `knowledge/` as source of truth** compiled idempotently into relational tables; DB owns dynamic user/workspace/ingestion state. |
| **Industry Taxonomy** | 20 industries, 61 sectors with strict slugs, buyers, systems of record, sensitivity, first jobs. | 30 industries, 100+ sectors, 18 cross-industry business functions, optional ISIC/NAICS/NIC mapping. | **2-Axis Orthogonal Taxonomy**: 30 Industries × 18 Cross-Industry Functions. All 61 `TAXONOMY.md` sectors preserved verbatim with buyer, system of record, sensitivity, and first job metadata. `customer-service`, `human-resources`, `research` become Business Functions + cross-linked industry sectors so no slug breaks. |
| **Use-Case Schema** | Single `industry`/`sector`, strict `boundary`, `topology`, `state`, `controls`, `week_one`, `failure_that_blocks_demo`. | Many-to-many `industry_ids[]`, `business_function_ids[]`, `ai_assessment`, `implementation`, `provenance`. | **Canonical Schema v1.0**: Requires `primary_industry` + `primary_sector` (Track A) AND supports `secondary_industries[]`, `business_functions[]`, `ai_assessment`, `provenance` (Track B). Introduces **Completeness Tiers**: `discovery` (L0–L1) → `blueprint` (L2) → `dossier` (L3–L4 build-ready). |
| **Pattern Vocabulary** | 8 strict agent/control patterns (`single-tool-agent` … `ui-operator`). | 18 broader AI/ML architecture patterns (ML, RAG, CV, Edge, Event-driven, etc.). | **2-Tier Pattern Hierarchy**: 18 System Architecture Patterns; agentic patterns carry a canonical `topology_type` mapping 1:1 to `SPEC.md`'s 8 slugs. |
| **AI Scope** | Focused on AI Agents (plus `solver-backed` hybrid). | Full AI spectrum: rules, SQL, traditional ML, DL, CV, forecasting, optimization, RAG, agents. | **Adopt Track B's full spectrum + "No-AI First" rule**. Every use case includes an explicit `ai_assessment.necessity` and `alternatives[]` field before recommending agents. |
| **Use-Case Detail UX** | Front-matter summary + 9 Markdown sections + sector table row. | 12 structured tabs (`Overview`, `Business Process`, `AI Suitability`, `Data`, `Architecture`, `Models`, `Workflow`, `Build Guide`, `Evaluation`, `Security`, `Resources`, `Roadmap`). | **12-Tab Detail View** where Track A's dossier sections map cleanly into tabs (e.g., `Boundary` & `Controls` → *Security*; `Topology` → *Architecture* + *Workflow*; `Week-One Slice` → *Build Guide* + *Roadmap*). |
| **Auth & Tenancy** | No accounts, no login. | OAuth/OIDC, RBAC, tenant isolation. | **Pluggable `AUTH_MODE`**: `local` (default single-user admin, zero setup) vs. `oidc` (production JWT/OIDC with `viewer`, `contributor`, `reviewer`, `admin` roles + workspace tenant scoping). |
| **AI Runtime** | App never hosts model calls; engineer runs prototypes locally. | Optional LLM features (Opportunity Finder, Spec enrichment, Ingestion extraction) via Ollama or API. | **Strict Separation**: Platform never executes target use-case agents in production; platform's own optional AI assistants run through a rate-limited, sandboxed Provider Adapter disabled by default when no key/Ollama is configured. |
| **Verification & Provenance** | `status: draft \| review \| ready`; `supersedes` for immutable IDs. | Verification Levels L0–L4 + 7 provenance tags (`source_verified` … `unverified`). | **Dual Lifecycle State**: Editorial status (`draft \| review \| ready \| deprecated`) + Evidence Verification Level (`L0..L4`) + Claim-level Provenance badge (never silently promote `ai_generated` to `source_verified`). |
| **Target Content Volume** | Start with 1 `ready` dossier per sector on-ramp; no bulk import. | 30 industries, 100+ sectors, 50 deep blueprints, 500+ discovery entries. | **Wave-Based Content Delivery**: Ship 12 flagship `dossier`-tier use cases (Wave 0) → 50 `blueprint`-tier (Wave 1) → 500+ `discovery`-tier via human-gated ingestion (Wave 2), with UI badges clearly separating tiers. |

### 2.2 Concrete Defects Found in Existing Documentation

1. **Non-Executable Schema (`templates/use-case.schema.yaml`)**: Uses human-readable pseudo-syntax (`enum [draft, review, ready]`, `string[]`) that cannot be executed by `jsonschema`, `ajv`, or `Pydantic`. Must be replaced/backed by machine-readable **JSON Schema Draft 2020-12** (`knowledge/schemas/use-case.schema.json`).
2. **Truncated PRD (`docs/usecase-prd0.md`)**: Begins abruptly at `# 4. Industry, sector and business function classification`; Sections 1–3 (Vision, Problem Statement, Personas) are missing.
3. **Stripped & Corrupted Diagrams in `docs/usecase-prd0.md`**:
   - Empty diagram placeholders at §10.2, §11.1, §16.4, §19.1, and §20.1.
   - Line 1126 (§21.1) contains a corrupted raw CSS/SVG string (`#chatgpt-mermaid-_r_1rv_...`) instead of clean Mermaid syntax.
4. **URL Tracking Pollution (`docs/usecase-prd0.md` §13.3, §14.1)**: Reference URLs include `?utm_source=chatgpt.com` query parameters; the ingestion pipeline and seed data must strip tracking parameters and canonicalize URLs.
5. **Duplicate Specification File**: `docs/usecase-spec.md` is a 100% duplicate of `docs/usecase-prd0.md` §28. Consolidate into a single canonical architecture & prompt reference to prevent drift.
6. **Framework Enum Drift**: `templates/use-case.schema.yaml` lists `[langgraph, crewai, autogen, agno, llamaindex, uagents, other]` while `usecase-prd0.md` §11.2 adds `pydantic-ai`, `openai-agents-sdk`, `google-adk`, `langchain`, `scikit-learn`, `xgboost`, `pytorch`, `ultralytics`, `ortools`, `mcp`. Must expand into a controlled `frameworks` registry table rather than a brittle hardcoded enum.

---

## 3. Architecture Decision Records (ADRs)

| ADR | Decision | Rationale & Trade-offs |
|---|---|---|
| **ADR-001** | **Modular Monolith (FastAPI + React 19 SPA)** | Avoids distributed systems tax (service discovery, eventual consistency, cross-service auth) while enforcing strict internal module boundaries (`backend/app/modules/<domain>`). Easy to split `ingestion` or `ai` workers later if load demands. |
| **ADR-002** | **Git-First Knowledge Lake + Deterministic DB Compiler** | Satisfies Track A's PR-reviewability and Track B's relational querying simultaneously. Compiler runs in <5s on 1,000 files, validates every record, computes content hashes, and upserts atomically. |
| **ADR-003** | **SQLite (WAL + FTS5) for Dev, PostgreSQL 16 (FTS + pgvector) for Prod** | Zero-container local onboarding (`uvicorn` + `vite` works out of the box), with SQLAlchemy 2.0 + Alembic migrations and a repository-level `SearchBackend` abstraction that transparently switches between SQLite FTS5 and PostgreSQL `tsvector` + `pgvector`. |
| **ADR-004** | **Deterministic Core, Optional LLM Enrichment** | AI Suitability Matrix, Feasibility Calculator, Schema/Invariant Validator, Duplicate Hashing, and DOC-01..DOC-14 structural scaffolding run deterministically without LLMs. LLMs (Ollama / OpenAI / Anthropic / Gemini) are strictly opt-in enhancers behind a unified `LLMProvider` interface with explicit `ai_generated` provenance tagging. |
| **ADR-005** | **Policy-as-Code Domain Safety Engine** | Encodes all 10 `SPEC.md` dossier rules and 10 industry domain rules (Healthcare no-diagnosis, Finance no-trading, Legal span-required, HR no-ranking, Cybersecurity defensive-only, Regulated synthetic-only + human gate) as executable Python validators run in both CI and Admin Review APIs. |
| **ADR-006** | **React 19 + TypeScript + Vite + Tailwind CSS + shadcn/ui** | Matches both user global stack standards and PRD stack. Uses TanStack Query for server state, Zustand for workspace UI state, React Flow + Mermaid for interactive architecture/workflow diagrams, and Recharts for evaluation/feasibility visuals. |

---

## 4. Target System Architecture & Design

### 4.1 High-Level System Architecture

```mermaid
flowchart TD
    subgraph P1["Plane 1: Git-First Knowledge Lake (Authoritative Content)"]
        KFiles["knowledge/ (YAML + Markdown Dossiers)"]
        Schemas["knowledge/schemas/ (JSON Schema 2020-12)"]
        CIVal["CI Policy & Invariant Validator"]
        KFiles --> CIVal
        Schemas --> CIVal
    end

    subgraph P2["Plane 2: Modular Monolith Backend (Python / FastAPI)"]
        Compiler["Knowledge Compiler & Indexer"]
        API["REST API Layer (/api/v1/* + SSE)"]

        subgraph Modules["Domain Modules"]
            CatMod["Catalog & Taxonomy"]
            SearchMod["Hybrid Search (FTS5 / pgvector)"]
            OppMod["Opportunity Finder & Feasibility Engine"]
            WorkMod["Engineering Workspace & Spec Gen"]
            EvalMod["Evaluation Lab & Experiment Tracker"]
            LearnMod["Learning Roadmaps"]
            GovMod["Governance, Safety & Review Queue"]
            IngestMod["Sandboxed Ingestion Pipeline (APScheduler)"]
        end

        LLMAdapter["Provider-Independent LLM Adapter (Disabled | Ollama | Cloud)"]
        SafetyGate["Domain Safety & Provenance Gate"]

        Compiler --> DB[("SQLite WAL (Dev) / PostgreSQL 16 + pgvector (Prod)")]
        API --> Modules
        Modules --> DB
        OppMod --> LLMAdapter
        WorkMod --> LLMAdapter
        IngestMod --> LLMAdapter
        IngestMod --> SafetyGate
        SafetyGate --> GovMod
    end

    subgraph P3["Plane 3: Frontend SPA (React 19 / TS / Vite / Tailwind / shadcn/ui)"]
        Shell["App Shell (Collapsible Sidebar, Global Search, Mobile Drawer)"]
        Explorer["Explorers (Industries, Processes, Use Cases, Tech, Arch, GitHub, Datasets)"]
        Interactive["Interactive Tools (Opportunity Finder, Workspace, Eval Lab, Admin)"]
        Shell --> Explorer
        Shell --> Interactive
        Explorer --> API
        Interactive --> API
    end

    KFiles --> Compiler
    ExtGit["External Sources (GitHub API, HF, Kaggle, arXiv)"] --> IngestMod
```

### 4.2 Core Knowledge Graph & Relational Data Model

The relational schema models the full Track B knowledge chain (`Industry → Sector → Domain → Business Process → Stakeholder → Business Problem → AI Opportunity → Use Case → Technology → Algorithm → Architecture → Implementation → Evaluation → Deployment`) while preserving Track A's strict execution dossier fields.

```mermaid
erDiagram
    INDUSTRIES ||--o{ SECTORS : contains
    SECTORS ||--o{ DOMAINS : contains
    DOMAINS ||--o{ BUSINESS_PROCESSES : defines
    BUSINESS_PROCESSES ||--o{ BUSINESS_PROBLEMS : exhibits
    BUSINESS_FUNCTIONS ||--o{ USE_CASE_FUNCTIONS : classifies

    USE_CASES ||--o{ USE_CASE_VERSIONS : versions
    USE_CASES }o--|| INDUSTRIES : primary_industry
    USE_CASES }o--|| SECTORS : primary_sector
    USE_CASES ||--o{ USE_CASE_INDUSTRIES : secondary_industries
    USE_CASES ||--o{ USE_CASE_FUNCTIONS : functions
    USE_CASES ||--o{ USE_CASE_TECHNOLOGIES : uses_tech
    USE_CASES ||--o{ USE_CASE_ALGORITHMS : uses_algo
    USE_CASES ||--o{ USE_CASE_PATTERNS : implements_pattern
    USE_CASES ||--o{ USE_CASE_RESOURCES : references

    TECHNOLOGIES ||--o{ ALGORITHMS : groups
    ARCHITECTURE_PATTERNS ||--o{ USE_CASE_PATTERNS : applied_in
    REPOSITORIES ||--o{ USE_CASE_RESOURCES : linked_to
    DATASETS ||--o{ USE_CASE_RESOURCES : linked_to
    RESEARCH_PAPERS ||--o{ USE_CASE_RESOURCES : linked_to

    PROJECTS }o--o| USE_CASES : instantiates
    PROJECTS ||--o{ PROJECT_DOCUMENTS : generates
    PROJECTS ||--o{ PROJECT_TASKS : tracks
    PROJECTS ||--o{ EVALUATION_EXPERIMENTS : evaluates
    EVALUATION_EXPERIMENTS ||--o{ EVALUATION_RESULTS : records

    INGESTION_JOBS ||--o{ REVIEW_QUEUE_ITEMS : stages
    REVIEW_QUEUE_ITEMS ||--o{ AUDIT_LOGS : logs
```

#### Table Groups & Key Invariants

1. **Taxonomy & Business Context**: `industries` (with optional `isic_code`, `naics_code`, `nic_code`, `liability_statement`), `sectors` (with `buyer`, `system_of_record`, `sensitivity`, `first_job`, `week_one_boundary`), `domains`, `business_functions`, `business_processes`, `stakeholders`, `business_problems`.
2. **Use Cases (Unified Dossier + Blueprint)**: `use_cases` stores indexed columns (`id`, `slug`, `title`, `summary`, `primary_industry_id`, `primary_sector_id`, `completeness_tier` [`discovery|blueprint|dossier`], `editorial_status` [`draft|review|ready|deprecated`], `verification_level` [`L0..L4`], `provenance_status`, `difficulty`, `sensitivity`, `primary_pattern_id`, `supersedes_id`, `content_hash`) plus structured JSONB/JSON columns for `boundary`, `topology`, `data_contract`, `state_contract`, `controls`, `ai_assessment`, `evaluation_spec`, `week_one_slice`, and `markdown_body`. `use_case_versions` maintains immutable historical snapshots.
3. **AI & Architecture Knowledge**: `technologies` (12 categories), `algorithms` (purpose, prerequisites, working principle, limitations, metrics), `frameworks` (controlled registry), `architecture_patterns` (18 patterns, with `agent_topology_slug` for the 8 `SPEC.md` patterns).
4. **External Resources**: `repositories` (GitHub metadata + `verification_level` L0–L4 + license + security flags + `last_checked_at`), `datasets` (source, format, size, privacy/license, synthetic alternatives), `research_papers` (arXiv/DOI, verified URL, summary).
5. **Interactive Workspace & Evaluation**: `projects` (scope: `poc|mvp|research|enterprise`, constraints JSON, selected architecture), `project_documents` (`DOC-01`..`DOC-14` with editable markdown + `is_ai_enriched` flag), `project_tasks`, `opportunity_assessments` (inputs, rule-engine decision, weighted feasibility score), `evaluation_cases` (golden sets), `evaluation_experiments`, `evaluation_results` (strictly tagged `execution_type: real | simulated`).
6. **Learning & Governance**: `learning_paths` (8 layers + 9 role paths), `learning_modules`, `users` (local/OIDC), `bookmarks`, `ingestion_jobs`, `review_queue_items`, `audit_logs`.

### 4.3 Canonical Use-Case Validation & Domain Safety Engine

Every `dossier`-tier use case MUST pass **two validation layers** before reaching `review` or `ready` status:

1. **Layer 1 — JSON Schema Draft 2020-12** (`knowledge/schemas/use-case.schema.json`): Strict type, required keys, enum, and `additionalProperties: false` checks.
2. **Layer 2 — Cross-Field & Domain Policy Engine** (`backend/app/governance/validator.py`):
   - **Rule 1–10 (`SPEC.md` Invariants)**:
     - `primary_industry` and `primary_sector` exist in taxonomy.
     - If agentic pattern, `patterns[0] == topology.type` and every role in body exists in `topology.roles`.
     - `writes == []` OR every write has a matching `human_gates` entry; sending a message, opening a ticket, or calling a counterparty counts as a write.
     - `approver == "none"` is **rejected** unless `writes == []` and no outward messaging exists.
     - `prompt_forbidden` explicitly forbids credentials/secrets and unnecessary regulated identifiers.
     - `evaluation.metrics` has ≥2 metrics (≥1 grounding/boundary metric + ≥1 task metric), non-vague `demo_bar` (rejects placeholders like "looks good"), and non-empty `failure_that_blocks_demo`.
     - `demo_dataset` cannot reference production systems ("production warehouse", "live EHR").
     - `week_one.non_goals` overlaps with high-risk `boundary.out_of_scope`.
     - `status` transitions obey `draft → review → ready` (material diff on `boundary` or `evaluation` forces demotion to `review`).
     - `id` is immutable; replacements must set `supersedes`.
   - **10 Industry Domain Rules (`SPEC.md` § Domain rules)**:
     - `regulated` sensitivity enforces synthetic-only dataset + human gate on all outward actions + non-empty `controls.regulations`.
     - `healthcare` rejects diagnosis/prescribing/EHR-write in week-one scope.
     - `finance` rejects autonomous order execution without sandbox + kill switch + human release.
     - `cybersecurity` rejects offensive payloads/exploit procedures (defensive-only catalog).
     - `legal` mandates citation spans and forbids "safe to sign" / privilege determinations.
     - `human-resources` forbids candidate ranking as hiring decision or protected-class inference.

### 4.4 API Architecture (`/api/v1`)

- **Design Standards**: OpenAPI 3.1 auto-generated by FastAPI, Pydantic v2 strict schemas, cursor/offset pagination (`{items, total, limit, offset}`), standardized RFC 7807 Problem Details errors, ETag caching on compiled read-only catalog endpoints, rate limiting (`slowapi`), and Server-Sent Events (SSE) for streaming AI responses with client cancellation (`AbortController`).
- **Core Endpoint Groups**:
  - **Catalog & Discovery**: `GET /api/v1/industries`, `/industries/{slug}`, `/sectors`, `/business-functions`, `/processes`, `/use-cases` (multi-facet filters: industry, sector, function, pattern, tech, framework, difficulty, sensitivity, tier, status), `/use-cases/{id}`, `/use-cases/compare?ids=...`, `/search` (unified global FTS + optional vector hybrid).
  - **AI & Reference Libraries**: `GET /api/v1/technologies`, `/algorithms`, `/algorithms/{id}`, `/architectures`, `/architectures/{id}`, `/frameworks`, `/repositories`, `/datasets`, `/papers`, `/learning-paths`.
  - **Intelligence & Assessment**: `POST /api/v1/ai/assess` (deterministic AI Necessity Matrix + optional LLM rationale), `POST /api/v1/ai/discover` (multi-input opportunity finder), `POST /api/v1/ai/feasibility` (weighted scoring engine with configurable industry weights + independent regulatory hard-gates).
  - **Engineering Workspace**: `POST /api/v1/projects`, `GET/PATCH /api/v1/projects/{id}`, `POST /api/v1/projects/{id}/specifications` (generates `DOC-01..DOC-14`), `GET /api/v1/projects/{id}/export?format=md|json|coding-kit` (exports `CLAUDE.md` / `AGENTS.md` / Copilot engineering context pack).
  - **Evaluation & Governance**: `POST/GET /api/v1/evaluations`, `POST /api/v1/evaluations/{id}/runs`, `POST /api/v1/admin/ingestion` (authorized GitHub/dataset ingestion), `GET/POST /api/v1/admin/reviews` (human-in-the-loop approval queue), `POST /api/v1/admin/validate` (on-demand dossier/policy check), `GET /api/v1/health`.

### 4.5 Security, Threat Model & Untrusted Content Controls

Because the platform ingests third-party GitHub repositories and user-supplied process documents, it enforces defense-in-depth aligned with **OWASP LLM Top 10** and **NIST AI RMF**:

1. **Untrusted Content Isolation**: Ingested READMEs, code snippets, and uploaded SOPs are parsed as untrusted data—never executed on the API host. Markdown rendering uses strict HTML sanitization (`rehype-sanitize` / DOMPurify) preventing XSS.
2. **Prompt Injection Defense**: All optional LLM calls wrap untrusted external content in explicit XML data delimiters (`<untrusted_source>...</untrusted_source>`) with strict system instructions and Pydantic structured output schemas (zero arbitrary tool-calling during ingestion).
3. **Anti-Hallucination & Provenance Controls**:
   - External URLs (GitHub repos, datasets, papers) undergo automated HTTP HEAD/GET liveness verification and URL canonicalization (stripping tracking params).
   - Every AI-drafted record enters the `review_queue` with `provenance_status: ai_generated` and `verification_level: L0`. Promotion to `source_verified` or `expert_reviewed` requires explicit human approval recorded in `audit_logs`.
4. **Secret & Cost Governance**: API keys live exclusively server-side in environment variables (never exposed to browser). LLM adapter enforces per-session token budgets, max concurrency, timeouts, and circuit breakers.
5. **Safe Prototype Execution Boundary**: Level 3 (`Execution verified`) repo testing happens strictly in ephemeral, network-restricted Docker containers with no host mounts and read-only rootfs—never inside the backend container.

### 4.6 Frontend UX & Information Architecture

- **Visual System**: Clean, light-first engineering interface (optional dark mode), compact information density, high contrast (WCAG 2.2 AA), zero decorative vanity dashboards or oversized hero cards.
- **Navigation Shell**: Persistent collapsible left sidebar (desktop) + responsive drawer (mobile) + global `Cmd+K` search bar + breadcrumbs + deep-linkable URL filter state.
- **Top-Level Routes** (covering all 16 modules cleanly):
  - `/` — Home (5-question orientation, global search, industry/tech quick-launch, featured blueprints, beginner on-ramps)
  - `/industries` & `/industries/:slug` — Industry Explorer (12-section industry intelligence + sector table + processes)
  - `/processes` — Cross-Industry Business Process Explorer
  - `/use-cases`, `/use-cases/:id` (12-tab detail view), `/use-cases/compare` — AI Use Case Library
  - `/finder` — AI Opportunity Finder & Feasibility Calculator
  - `/technologies` & `/algorithms/:slug` — AI Technology & Algorithm Explorer
  - `/architectures` & `/architectures/:slug` — Architecture Pattern Library (with interactive React Flow / Mermaid diagrams)
  - `/repositories`, `/datasets`, `/frameworks`, `/research` — Reference Intelligence Hub
  - `/workspace` & `/workspace/:projectId` — Engineering Workspace (`DOC-01..DOC-14` editor & exporter)
  - `/evaluation` — AI Evaluation & Testing Lab
  - `/learning` — 8-Layer & Role-Based Learning Roadmaps
  - `/governance` & `/admin` — Security/Governance Library & Knowledge Review Administration
  - `/start` — Engineer Start Guide (rendered from `ENGINEER-START.md`)

### 4.7 Target Monorepo Directory Structure

```text
industry-agent-studio/
├── docs/                           # Specifications, ADRs, implementation plan
│   ├── SPEC.md
│   ├── TAXONOMY.md
│   ├── ENGINEER-START.md
│   ├── IMPLEMENTATION_PLAN.md      # This master blueprint
│   └── archive/                    # Original usecase-prd0.md / usecase-spec.md for traceability
├── templates/                      # Authoring templates (kept synced with schemas)
│   ├── use-case.md
│   └── use-case.schema.yaml
├── knowledge/                      # Git-first authoritative knowledge lake (separate from app code)
│   ├── schemas/                    # Machine-readable JSON Schema Draft 2020-12 files
│   ├── taxonomy/                   # industries.yaml, sectors.yaml, business-functions.yaml
│   ├── use-cases/                  # Canonical dossiers & blueprints (<id>.md with YAML front matter)
│   ├── technologies/               # 12 tech categories + algorithms
│   ├── architectures/              # 18 reusable architecture patterns + Mermaid specs
│   ├── frameworks/                 # Controlled framework & tool registry
│   ├── repositories/               # Curated GitHub repo metadata (L0-L4 verified)
│   ├── datasets/                   # Curated dataset intelligence records
│   ├── research-papers/            # Verified paper metadata
│   └── learning-paths/             # 8 layers + 9 role-based roadmaps
├── backend/
│   ├── pyproject.toml
│   ├── alembic/                    # Database migrations
│   └── app/
│       ├── main.py
│       ├── core/                   # config, db, auth (local|oidc), logging, errors, rate_limit
│       ├── models/                 # SQLAlchemy 2.0 ORM models
│       ├── schemas/                # Pydantic v2 API & domain schemas
│       ├── compiler/               # Deterministic knowledge/ -> DB compiler & hash diffing
│       ├── search/                 # SearchBackend interface (SQLite FTS5 + Postgres FTS/pgvector)
│       ├── governance/             # 10-rule dossier validator, 10 domain rules, review workflow
│       ├── modules/                # catalog, finder, workspace, evaluation, learning, admin
│       ├── ingestion/              # GitHub API client, parser, URL verifier, deduplicator, scheduler
│       ├── ai/                     # Provider-independent LLM adapter (none|ollama|openai|gemini|anthropic)
│       └── tests/                  # Pytest unit, integration, contract, and policy tests
├── frontend/
│   ├── package.json
│   └── src/
│       ├── app/                    # Router, providers (TanStack Query), theme
│       ├── components/             # shadcn/ui primitives + shared tables, badges, diagrams, search
│       ├── layouts/                # Collapsible sidebar, mobile drawer, breadcrumbs
│       ├── features/               # Feature slices matching the 16 modules
│       ├── services/               # Typed OpenAPI client
│       └── tests/                  # Vitest + Testing Library + Playwright E2E
├── prototypes/                     # Optional runnable week-one reference agents linked from dossiers
├── scripts/                        # CLI tools: validate_knowledge.py, compile_knowledge.py, check_links.py
├── .github/workflows/              # ci-knowledge.yml, ci-backend.yml, ci-frontend.yml, ci-e2e.yml
├── docker-compose.yml              # Local full-stack (Postgres+pgvector, Backend, Frontend, optional Ollama)
└── .env.example
```

---

## 5. Phased Implementation Plan (8 Testable Phases)

Each phase is strictly time-boxed, delivers a **vertical, runnable, tested increment**, and has an explicit **Exit Gate**. Do not advance to the next phase until the current phase's automated tests and acceptance criteria pass.

---

### Phase 0: Architecture Alignment, Schema Hardening & Knowledge Foundation
**Target Duration:** 3–4 days (Week 1)
**Goal:** Resolve all spec conflicts, replace pseudo-schemas with executable JSON Schema 2020-12, build the Policy-as-Code Validator, and establish the Git-first `knowledge/` lake.

#### Scope
- **In Scope:**
  - Create `knowledge/schemas/` with JSON Schema Draft 2020-12 files for `use-case`, `industry`, `sector`, `business-function`, `technology`, `algorithm`, `architecture-pattern`, `repository`, `dataset`, `learning-path`.
  - Generate `knowledge/taxonomy/industries.yaml` (30 industries with ISIC/NAICS/NIC placeholders), `sectors.yaml` (preserving all 61 `TAXONOMY.md` sectors + new sectors), and `business-functions.yaml` (18 functions).
  - Build `scripts/validate_knowledge.py` enforcing:
    - JSON Schema validation (`jsonschema`).
    - All 10 `SPEC.md` cross-field invariants (`writes ↔ human_gates`, `patterns[0] == topology.type`, `demo_bar` specificity, `regulated` synthetic-only rule, etc.).
    - All 10 industry domain safety rules.
    - URL canonicalization check (rejects `utm_source` tracking params).
  - Author **3 Golden Fixture Dossiers** (`customer-service/contact-center`, `healthcare/clinical-operations`, `cybersecurity/vulnerability-management`) at `ready` status to test every schema branch and domain rule.
  - Set up GitHub Actions workflow `.github/workflows/ci-knowledge.yml` running the validator on every PR.
- **Out of Scope:** Web UI, FastAPI server, LLM calls, bulk scraping.

#### Exit Gate (Acceptance Criteria)
- `python scripts/validate_knowledge.py` passes with 0 errors on all taxonomy files and 3 golden dossiers.
- Negative test suite (`pytest`) proves all 10 `SPEC.md` rules and 10 domain rules **fail loudly** on intentional violations (e.g., healthcare dossier proposing diagnosis, write without human gate, vague `demo_bar`).

---

### Phase 1: Backend Modular Monolith, Database & Knowledge Compiler
**Target Duration:** 1 week (Weeks 1–2)
**Goal:** Stand up the FastAPI modular monolith, SQLAlchemy 2.0 + Alembic schema, deterministic Knowledge Compiler, and Hybrid Search abstraction working locally on SQLite with zero external dependencies.

#### Scope
- **In Scope:**
  - Initialize `backend/` (`pyproject.toml` with `uv`/pip, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, Pytest, Ruff, Mypy).
  - Implement core relational ORM models + initial Alembic migration (compatible with both SQLite WAL and PostgreSQL 16).
  - Build `backend/app/compiler/` to parse `knowledge/` YAML + Markdown front matter, compute SHA-256 content hashes, and idempotently upsert into DB tables (with orphan detection and version snapshotting in `use_case_versions`).
  - Build `SearchBackend` abstraction with **SQLite FTS5** implementation (tokenizing titles, summaries, triggers, sectors, technologies, algorithms) and PostgreSQL `tsvector` implementation ready for prod.
  - Implement read-only Catalog REST APIs (`/api/v1/industries`, `/sectors`, `/business-functions`, `/processes`, `/use-cases`, `/use-cases/{id}`, `/use-cases/compare`, `/search`, `/health`) with pagination, multi-facet filtering, and RFC 7807 error handling.
  - Implement pluggable `AUTH_MODE=local` middleware (default single-user admin) + `AUTH_MODE=oidc` skeleton.
  - Provide `docker-compose.yml` (optional Postgres+pgvector profile) and `.env.example`.
- **Out of Scope:** Frontend UI, LLM integration, GitHub ingestion, Workspace/Evaluation write endpoints.

#### Exit Gate (Acceptance Criteria)
- `alembic upgrade head && python scripts/compile_knowledge.py` succeeds cleanly on a fresh SQLite DB and is idempotent on re-run (0 duplicate rows).
- OpenAPI 3.1 spec generates cleanly at `/docs`.
- Pytest suite achieves ≥85% coverage on compiler, validator, search, and catalog API endpoints; P95 local read latency <100 ms.

---

### Phase 2: Frontend Application Shell, Industry Explorer & Use-Case Library (P0 MVP)
**Target Duration:** 1.5–2 weeks (Weeks 2–4)
**Goal:** Deliver a production-grade, fast, accessible, light-themed React 19 web application covering the core P0 discovery journey (Home, Global Search, Industry Explorer, Business Process Explorer, Use-Case Library, 12-Tab Detail View, Comparison View, Engineer Start).

#### Scope
- **In Scope:**
  - Initialize `frontend/` with React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui, TanStack Query, Zustand, React Router, Mermaid, Vitest, Playwright.
  - Generate typed API client from FastAPI OpenAPI schema (`openapi-typescript`).
  - Build **App Shell**: Persistent collapsible left sidebar, mobile responsive drawer, `Cmd+K` Global Search modal across all entity types, breadcrumbs, optional dark mode toggle.
  - Build **Home** answering the 5 core questions (direct search, industry strip, technology pills, featured blueprints, beginner on-ramps — zero decorative filler).
  - Build **Industry Explorer** (`/industries`, `/industries/:slug`) showing all 12 industry intelligence sections (overview, ecosystem, sectors with system of record & sensitivity badges, roles, processes, challenges, regulations, terminology, linked use cases).
  - Build **Business Process Explorer** (`/processes`) with cross-industry business function pivot.
  - Build **AI Use Case Library** (`/use-cases`) with URL-synced multi-facet filters (industry, sector, business function, pattern, technology, difficulty, sensitivity, completeness tier, editorial status — hiding `draft` by default) + **Side-by-Side Comparison View** (`/use-cases/compare`).
  - Build **12-Tab Use-Case Detail Page** (`/use-cases/:id`) displaying visible provenance/verification/tier badges, interactive Mermaid topology/workflow diagrams, `SPEC.md` boundary/controls/eval tables, and Markdown/JSON export.
  - Expand **Content Wave 0**: Author 12 flagship `dossier`-tier use cases covering all 8 `SPEC.md` patterns plus non-agentic ML/Optimization baselines.
- **Out of Scope:** Opportunity Finder, Engineering Workspace, GitHub automated scraping, Evaluation Lab.

#### Exit Gate (Acceptance Criteria)
- Full discovery flow (Home → Industry → Sector/Process → Use Case 12 Tabs → Compare → Export Markdown) works end-to-end with zero paid API keys.
- Vitest component tests + Playwright smoke E2E tests pass on desktop (`1440×900`) and mobile (`390×844`) viewports.
- Lighthouse accessibility score ≥95; initial page load <2s locally.

---

### Phase 3: Knowledge Ecosystem Modules & Sandboxed Ingestion Pipeline
**Target Duration:** 1.5 weeks (Weeks 4–5)
**Goal:** Ship the remaining P0 reference libraries (Technologies & Algorithms, Architecture Patterns, GitHub Repository Intelligence, Dataset Explorer, Framework & Tool Explorer) and the human-gated ingestion pipeline.

#### Scope
- **In Scope:**
  - **Technology & Algorithm Explorer** (`/technologies`, `/algorithms/:slug`): 12 AI categories + 25–50 structured algorithm pages (purpose, prerequisites, working principle, limitations, metrics, linked datasets & use cases).
  - **Architecture Pattern Library** (`/architectures`, `/architectures/:slug`): All 18 reusable patterns (mapping the 8 `SPEC.md` agentic patterns) with interactive React Flow / Mermaid diagrams, trade-offs, failure modes, and cost profiles.
  - **GitHub Repository Intelligence** (`/repositories`): Metadata table + detail view with Verification Level badges (`L0..L4`), license flags, dependency/cost warnings, and linked use cases. Seeded from verified inspection of `500-AI-Agents-Projects`, `AwesomeAIAgentUseCases`, and `fetchai/innovation-lab-examples` (zero fabricated URLs).
  - **Dataset Explorer** (`/datasets`) & **Framework/Tool Explorer** (`/frameworks`): Provenance, license, privacy/synthetic alternatives, and side-by-side framework comparison matrix.
  - **Sandboxed Ingestion Pipeline (`backend/app/ingestion/`)**:
    - GitHub REST API collector (with rate-limit backoff & ETag caching).
    - Deterministic Markdown/README/`metadata.yaml` parser (treats all input as untrusted).
    - Deduplicator (canonical URL matching + content SHA-256 + optional embedding cosine similarity).
    - Automated URL liveness checker (`scripts/check_links.py`).
    - Optional LLM draft extractor (strictly behind `LLMProvider`, outputting `provenance_status: ai_generated`, `verification_level: L0`).
    - Stages all outputs into `review_queue_items` — **never auto-publishes**.
  - **Knowledge Administration UI (`/admin`)**: Trigger authorized ingestion jobs, inspect diffs, run on-demand Policy Validator, approve/reject staged entries into `knowledge/` or DB with full `audit_logs`.
- **Out of Scope:** Automated execution of untrusted third-party repo code on the host.

#### Exit Gate (Acceptance Criteria)
- Ingesting a test subset of the 3 reference GitHub repos populates `review_queue_items` with canonicalized URLs, detected licenses, and `L0`/`L1` status; duplicate re-ingestion is a no-op.
- Attempting to publish an unreviewed `ai_generated` item directly to `source_verified` is blocked by backend policy tests.

---

### Phase 4: AI Opportunity Finder, Suitability Matrix & Feasibility Engine
**Target Duration:** 1 week (Weeks 5–6)
**Goal:** Enable engineers to start from an unstructured business problem, SOP, or existing system and receive an honest AI vs. Non-AI recommendation plus a configurable feasibility score.

#### Scope
- **In Scope:**
  - **Deterministic AI Necessity Decision Engine (`backend/app/modules/finder/necessity.py`)**:
    - Evaluates structured inputs (industry, business process, problem type, determinism, data structure, latency, reversibility/risk).
    - Explicitly recommends **conventional software** (rule engine, SQL/BI, RPA/workflow automation) when AI is unnecessary, or traditional ML/optimization over LLM agents.
    - Matches existing catalog use cases, patterns, and datasets via hybrid search.
  - **Configurable Feasibility Calculator (`backend/app/modules/finder/feasibility.py`)**:
    - Default 6-dimension weighted scoring (Business Value 25%, Data Readiness 20%, AI Suitability 20%, Technical Feasibility 15%, Risk Controllability 10%, Measurable Outcomes 10%), customizable per industry by admins.
    - **Independent Regulatory & Safety Hard-Gates**: High-risk / `regulated` flags trigger mandatory approval-gate warnings regardless of numeric score.
  - **Optional LLM Problem Decomposer**: When an LLM provider (Ollama or cloud) is configured, parses pasted problem descriptions or uploaded plain-text/Markdown SOPs (inside `<untrusted_source>` delimiters) into structured candidate opportunities with SSE streaming and cancellation.
  - **Frontend UI (`/finder`)**: Multi-input discovery wizard, interactive Recharts radar/bar feasibility breakdown, AI vs. Non-AI rationale card, and one-click "Convert to Engineering Project" handoff.
- **Out of Scope:** Direct enterprise SaaS connectors (ServiceNow/Jira live API integrations).

#### Exit Gate (Acceptance Criteria)
- Deterministic unit tests verify that fixed-rule, simple-reporting, and deterministic-transfer scenarios recommend **No AI** (Rule Engine / SQL / RPA).
- Feasibility calculator persists assessments, respects custom industry weights, and surfaces regulatory hard-gates even when score >85/100.
- Works 100% deterministically when `LLM_PROVIDER=none`, and streams cleanly when `LLM_PROVIDER=ollama` (tested with mock provider in CI).

---

### Phase 5: Engineering Workspace & Automated Specification Generator (`DOC-01..DOC-14`)
**Target Duration:** 1.5 weeks (Weeks 6–7)
**Goal:** Convert any catalog use case or discovered opportunity into a structured, editable engineering project with 14 standardized specifications and an AI Coding Assistant Context Kit.

#### Scope
- **In Scope:**
  - **Project Lifecycle Backend (`backend/app/modules/workspace/`)**:
    - CRUD for `projects` (scope: `poc | mvp | research | enterprise`, constraints: budget, team size, timeline, data availability, deployment target, selected architecture/stack).
    - **Deterministic Template Specification Engine**: Hydrates all 14 documents (`DOC-01` Business Requirements through `DOC-14` Operations Guide) directly from the linked use-case dossier, taxonomy metadata, domain safety rules, and project constraints—producing complete, coherent Markdown even without an LLM.
    - **Optional LLM Enrichment**: Per-document opt-in refinement via `LLMProvider` (SSE streamed), marking enriched sections with explicit `ai_generated` metadata and diff view so engineers review before saving.
    - **AI Coding Assistant Kit Exporter**: Generates tailored engineering context bundles (`CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `implementation-checklist.md`) containing approved requirements, architecture constraints, security/data rules, test cases, and "inspect existing code first" directives.
    - **Prototype Scaffold Exporter**: Optionally exports a `SPEC.md`-compliant week-one prototype starter (`metadata.yaml`, `.env.example`, `README.md`, `eval_harness.py` stub) pointing back to the dossier ID.
  - **Frontend UI (`/workspace`, `/workspace/:projectId`)**: 7-step project creation wizard, split-pane document navigator & Markdown editor for `DOC-01..DOC-14`, phase/task tracker, and one-click ZIP/Markdown/JSON export.
- **Out of Scope:** In-browser code execution / cloud IDE hosting.

#### Exit Gate (Acceptance Criteria)
- Creating a project from any `dossier` generates all 14 valid, non-empty documents deterministically in <2s.
- Edits persist across reloads; exported ZIP contains all 14 docs + valid `CLAUDE.md` / `AGENTS.md` + `metadata.yaml`.
- Automated tests verify that domain safety rules (e.g., HIPAA/no-diagnosis for Healthcare) automatically propagate into `DOC-09` (Security & Compliance) and `DOC-13` (AI Coding Instructions).

---

### Phase 6: AI Evaluation Lab, Learning Roadmaps, Research Library & Governance Center
**Target Duration:** 1.5 weeks (Weeks 7–8)
**Goal:** Complete the P1 engineering intelligence modules: 8-layer AI Evaluation Lab, role-based Learning Roadmaps, Research Paper Library, and Security & Governance Knowledge Center.

#### Scope
- **In Scope:**
  - **AI Evaluation & Testing Lab (`/evaluation`)**:
    - Structured golden-set editor (input, expected shape, refusal/edge-case tag, `failure_that_blocks_demo` rule).
    - Support for all 8 evaluation layers (Data, Model, Retrieval, Generation, Agent, Security, System, Business) and technology-specific metric templates (F1/AUROC, MAE/RMSE, mAP, Recall@K, Faithfulness, Span Exact Match, Escalation Precision, Boundary Compliance).
    - Experiment run recorder with model name, temperature, baseline comparison, Recharts comparison charts, and mandatory `execution_type: real | simulated` badge.
    - Deployment readiness gate (automatically flags **BLOCKED** if `failure_that_blocks_demo` occurred, even if aggregate metrics pass).
  - **Learning Roadmaps (`/learning`)**:
    - 8-layer progressive AI engineering curriculum + 9 role-based paths (Frontend AI, Backend AI, AI Agent, ML, Data Scientist, Solution Architect, Engineering Manager, Researcher, Forward Deployed).
    - Prerequisite graph visualization and direct deep links to beginner/intermediate/advanced catalog projects.
  - **Research Library (`/research`)**: Verified paper metadata (arXiv/DOI) linked many-to-many to algorithms, patterns, and use cases.
  - **Security & Governance Center (`/governance`)**: Interactive threat matrix (NIST AI RMF + OWASP LLM Top 10), all 10 `SPEC.md` domain safety policies, jurisdiction/effective-date regulatory tracker, and audit log viewer.
- **Out of Scope:** Hosted GPU evaluation runner (engineers run evals locally and import JSON results or log via API).

#### Exit Gate (Acceptance Criteria)
- Evaluation Lab blocks deployment approval when a golden-set `failure_that_blocks_demo` is logged, verified by backend & UI tests.
- All 9 role-based learning paths render prerequisite links to real, existing catalog use cases (0 broken references).
- `real` vs `simulated` evaluation badges are visually distinct and enforced by API schema.

---

### Phase 7: Production Hardening, Semantic Search, Full Verification & Deployment
**Target Duration:** 1.5–2 weeks (Weeks 9–10)
**Goal:** Harden for production deployment (PostgreSQL + pgvector, OIDC auth, security audit, WCAG 2.2 AA accessibility, load/performance testing, CI/CD, and Content Wave 1).

#### Scope
- **In Scope:**
  - **PostgreSQL 16 + `pgvector` Hybrid Search**: Enable Reciprocal Rank Fusion (RRF) combining PostgreSQL `tsvector` BM25/ts_rank + `pgvector` cosine similarity when embeddings are configured, with graceful fallback to FTS-only.
  - **Production Auth & Multi-Tenancy**: Complete OIDC JWT verification, RBAC guards (`viewer`, `contributor`, `reviewer`, `admin`), and tenant-scoped workspace isolation tests.
  - **Observability**: OpenTelemetry instrumentation (FastAPI + SQLAlchemy traces) and optional Langfuse tracing inside `LLMProvider`.
  - **Automated Verification Suite**:
    - Backend Pytest (unit + integration + security/prompt-injection/RBAC tests).
    - Frontend Vitest + Playwright full E2E across all 16 modules (desktop + mobile).
    - Automated `axe-core` WCAG 2.2 AA accessibility audit in Playwright (0 critical/serious violations).
    - Security scanning: `bandit` + `pip-audit` (Python), `npm audit` (Frontend), Trivy container scan, OWASP ZAP baseline scan.
    - Performance benchmark (`k6` / `locust`) validating P95 read APIs <500 ms and search <1 s on 500+ seeded entries.
    - Tested PostgreSQL backup & restore runbook.
  - **Deployment Packaging**: Production multi-stage Dockerfiles, `docker-compose.prod.yml`, GitHub Actions CI/CD pipelines (`.github/workflows/ci-*.yml`).
- **Out of Scope:** Kubernetes multi-region federation (deferred until post-v1 scale demands).

#### Exit Gate (Acceptance Criteria)
- All CI checks green (Knowledge Validator, Backend Pytest, Frontend Vitest, Playwright E2E + axe-core A11y, Security Scans).
- Zero unresolved critical/high security findings.
- Load test report, backup/restore verification log, and known-limitations report committed under `docs/release/`.

---

## 6. Content Strategy & Seeding Waves (Solving the Content Bottleneck)

Application code will outpace manual content authoring unless decoupled into explicit **Content Waves** with visible UI tier badges:

| Wave | Target Milestone | Volume & Depth | Verification Standard |
|---|---|---|---|
| **Wave 0 (Golden Seed)** | End of Phase 2 | **30 industries, 61+ sectors, 18 functions, 12 `dossier`-tier use cases** (covering all 8 `SPEC.md` patterns + ML/Optimization/No-AI examples), 18 architecture patterns, 12 tech categories, 15 algorithms, 20 repos, 20 datasets. | 100% hand-authored, `ready` status, passes all 10 `SPEC.md` rules + domain rules, 0 broken links. |
| **Wave 1 (Launch Target)** | End of Phase 7 | **50 deep `blueprint`/`dossier` use cases** (at least 1 beginner + 1 intermediate/advanced across top 20 industries), 50+ algorithms, 100+ curated repos (`L1`–`L2`), 100+ mapped datasets, 15 learning paths. | Schema-valid + human expert reviewed (`expert_reviewed` / `source_verified`). |
| **Wave 2 (Scale)** | Post-v1 ongoing | **500+ `discovery`-tier entries** ingested via the Phase 3 semi-automated GitHub/dataset pipeline + community PRs. | Clearly badged as `discovery` (`L0`–`L1`) until promoted through `review_queue` to `blueprint`/`dossier`. |

---

## 7. Risk Register & Technical Mitigations

| # | Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| 1 | **Scope Explosion (16 modules at once)** | High | High | Strict 8-phase gating; P0 MVP ships in Phase 2 with working discovery before touching Workspace, Finder, or Eval Lab. |
| 2 | **Content Quality Erosion (shallow AI-slop entries)** | High | High | Mandatory Completeness Tiers (`discovery` vs `blueprint` vs `dossier`), Policy Validator rejecting vague `demo_bar`, and zero auto-publishing of `ai_generated` drafts. |
| 3 | **SQLite vs. PostgreSQL Drift** | Medium | Medium | Enforce SQLAlchemy 2.0 portable types, run Alembic migrations + integration tests against **both** SQLite and PostgreSQL (via Docker service) in GitHub Actions. |
| 4 | **Prompt Injection via Ingested GitHub Repos** | High | Medium | Deterministic parsing first; untrusted text isolated in XML delimiters; strict Pydantic structured outputs; zero tool execution during ingestion; sanitized Markdown rendering. |
| 5 | **Fabricated or Dead External Links** | Medium | High | Automated `check_links.py` HTTP verifier in CI + scheduled APScheduler freshness job flagging broken URLs as `outdated`. |
| 6 | **Schema Drift Between `templates/` and `backend/`** | Medium | Medium | Single source of truth in `knowledge/schemas/*.schema.json`; generate/validate Pydantic models and TypeScript types directly from canonical schemas. |
| 7 | **Uncontrolled LLM API Costs** | Medium | Low | Default `LLM_PROVIDER=none` (zero cost); server-side token budgets, per-IP rate limits, and Ollama local-first support. |
| 8 | **Safety Violations in Regulated Industries** | Critical | Low | Policy-as-Code domain rules engine blocks PRs and admin approvals lacking `human_gates`, synthetic datasets, or domain disclaimers. |

---

## 8. Immediate Next Steps (Day 1 Execution Checklist)

To begin **Phase 0** immediately:

1. **Archive/Deduplicate Docs**: Move `docs/usecase-spec.md` (duplicate of `usecase-prd0.md` §28) to `docs/archive/` and fix the corrupted Mermaid block at `docs/usecase-prd0.md:1126`.
2. **Author Canonical JSON Schemas**: Create `knowledge/schemas/use-case.schema.json`, `industry.schema.json`, and `sector.schema.json` (Draft 2020-12).
3. **Compile Initial Taxonomy YAML**: Convert `docs/TAXONOMY.md` (20 industries, 61 sectors) + `docs/usecase-prd0.md` §4.2–4.3 (30 industries, 18 business functions) into `knowledge/taxonomy/*.yaml`.
4. **Implement Policy Validator & Negative Tests**: Build `scripts/validate_knowledge.py` + Pytest suite verifying all 10 `SPEC.md` rules and 10 domain safety rules.
5. **Create First 3 Golden Dossiers**: Author `customer-support-resolve-or-escalate.md`, `clinical-discharge-followup-brief.md`, and `cyber-vulnerability-prioritization.md` in `knowledge/use-cases/` and verify CI passes.
