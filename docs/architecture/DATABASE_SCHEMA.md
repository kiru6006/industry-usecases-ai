# Database Schema Specification — SQLite Default (with PostgreSQL Scale-Up Path)

> **Default Engine:** SQLite 3.45+ (WAL mode, `foreign_keys = ON`, `FTS5`, `JSON1`), managed via SQLAlchemy 2.0 + Alembic.
> **Optional Production Scale-Up:** PostgreSQL 16 + `tsvector` + `pgvector` (zero ORM rewrite via portable SQLAlchemy types and `SearchBackend` abstraction).
> **Parent Blueprint:** [docs/IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md)

---

## 1. SQLite Production-Grade Configuration

SQLite is the **first-class default database** for local development and single-node deployments. Every SQLAlchemy connection initializes with strict reliability pragmas via an engine `connect` event listener:

```sql
PRAGMA journal_mode = WAL;          -- Concurrent readers + non-blocking writes
PRAGMA synchronous = NORMAL;        -- Safe durability with high write throughput in WAL
PRAGMA foreign_keys = ON;           -- Enforce referential integrity
PRAGMA busy_timeout = 5000;         -- Prevent transient SQLITE_BUSY under concurrent requests
PRAGMA cache_size = -64000;         -- 64 MB page cache
PRAGMA temp_store = MEMORY;         -- Faster sorting and FTS5 index merges
```

### Portability Rules (SQLite ↔ PostgreSQL)
1. Primary keys use `String(64)` (stable slugs like `customer-support-resolve-or-escalate` or UUIDv7 strings for dynamic records like `projects` and `audit_logs`).
2. Structured nested documents (`boundary`, `topology`, `evaluation_spec`, `constraints`) use SQLAlchemy `JSON` (stored as `TEXT`/JSON1 in SQLite, `JSONB` in PostgreSQL via `JSON().with_variant(JSONB, "postgresql")`).
3. Timestamps use timezone-aware ISO-8601 UTC (`DateTime(timezone=True)`).
4. Enum columns store lowercase string slugs validated at the Pydantic + DB `CHECK` constraint layer (avoiding rigid Postgres `CREATE TYPE` migration friction).

---

## 2. Entity-Relationship Overview

```mermaid
erDiagram
    industries ||--o{ sectors : "has"
    sectors ||--o{ domains : "has"
    domains ||--o{ business_processes : "defines"
    business_processes ||--o{ business_problems : "surfaces"

    use_cases }o--|| industries : "primary_industry"
    use_cases }o--|| sectors : "primary_sector"
    use_cases ||--o{ use_case_versions : "snapshots"
    use_cases ||--o{ use_case_industries : "secondary"
    use_cases ||--o{ use_case_functions : "maps"
    use_cases ||--o{ use_case_technologies : "uses"
    use_cases ||--o{ use_case_algorithms : "uses"
    use_cases ||--o{ use_case_patterns : "applies"
    use_cases ||--o{ use_case_resources : "cites"

    business_functions ||--o{ use_case_functions : "classifies"
    technologies ||--o{ algorithms : "groups"
    architecture_patterns ||--o{ use_case_patterns : "used_by"

    projects }o--o| use_cases : "based_on"
    projects ||--o{ project_documents : "owns"
    projects ||--o{ project_tasks : "tracks"
    projects ||--o{ evaluation_experiments : "tests"
    evaluation_experiments ||--o{ evaluation_results : "records"

    ingestion_jobs ||--o{ review_queue_items : "produces"
```

---

## 3. Table Specifications (13 Entity Groups)

### Group 1: Industry Taxonomy
- **`industries`**: `id (PK slug)`, `name`, `summary`, `operating_model`, `ecosystem_json`, `regulations_json`, `terminology_json`, `liability_statement`, `isic_code`, `naics_code`, `nic_code`, `content_hash`, `updated_at`.
- **`sectors`**: `id (PK slug)`, `industry_id (FK -> industries.id)`, `name`, `buyer`, `system_of_record`, `sensitivity (CHECK: public|internal|confidential|regulated)`, `first_job`, `default_pattern_id`, `week_one_boundary`, `content_hash`, `updated_at`.
- **`domains`**: `id (PK slug)`, `sector_id (FK -> sectors.id)`, `name`, `description`.

### Group 2: Business Knowledge
- **`business_functions`**: `id (PK slug)`, `name`, `description`, `ai_opportunities_json`.
- **`business_processes`**: `id (PK slug)`, `industry_id (FK)`, `sector_id (FK, nullable)`, `business_function_id (FK, nullable)`, `name`, `steps_json`, `existing_systems_json`, `data_ecosystem_json`.
- **`stakeholders`**: `id (PK)`, `industry_id (FK)`, `role_name`, `responsibilities`, `ai_opportunities_json`.
- **`business_problems`**: `id (PK)`, `process_id (FK)`, `statement`, `root_causes_json`, `impact_json`.

### Group 3: Use Cases (Unified Dossier + Blueprint)
- **`use_cases`**:
  - Identity & Classification: `id (PK kebab-case)`, `title`, `summary`, `version`, `primary_industry_id (FK)`, `primary_sector_id (FK)`, `primary_pattern_id (FK -> architecture_patterns.id)`.
  - Lifecycle & Governance: `completeness_tier (CHECK: discovery|blueprint|dossier)`, `editorial_status (CHECK: draft|review|ready|deprecated)`, `verification_level (CHECK: L0|L1|L2|L3|L4)`, `provenance_status (CHECK: source_verified|expert_reviewed|ai_generated|execution_verified|illustrative|outdated|unverified)`, `difficulty (CHECK: beginner|intermediate|advanced)`, `sensitivity (CHECK: public|internal|confidential|regulated)`, `supersedes_id (FK -> use_cases.id, nullable)`.
  - Structured Contracts (JSON): `actors_json`, `job_json`, `boundary_json`, `topology_json`, `data_contract_json`, `state_contract_json`, `controls_json`, `ai_assessment_json`, `evaluation_spec_json`, `stack_json`, `week_one_json`, `implementation_json`, `references_json`.
  - Narrative & Tracking: `markdown_body (TEXT)`, `source_file_path`, `content_hash (SHA-256)`, `last_verified_at`, `created_at`, `updated_at`.
- **`use_case_versions`**: `id (PK UUID)`, `use_case_id (FK)`, `version_number`, `snapshot_json`, `content_hash`, `change_reason`, `created_at`.

### Group 4: AI Knowledge
- **`technologies`**: `id (PK slug)`, `name`, `category_order`, `summary`, `capabilities_json`.
- **`algorithms`**: `id (PK slug)`, `technology_id (FK)`, `name`, `problem_category`, `purpose`, `prerequisites_json`, `working_principle`, `limitations_json`, `metrics_json`, `industry_applications_json`.
- **`frameworks`**: `id (PK slug)`, `name`, `category`, `language`, `license`, `docs_url`, `strengths_json`, `limitations_json`, `recommended_for_json`.

### Group 5: Architecture Patterns
- **`architecture_patterns`**: `id (PK slug)`, `name`, `category (ml|rag|agentic|multimodal|optimization|edge|verification)`, `agent_topology_slug (nullable, maps to SPEC.md 8 slugs)`, `summary`, `components_json`, `data_flow_mermaid`, `advantages_json`, `disadvantages_json`, `failure_modes_json`, `cost_profile`, `deployment_options_json`.

### Group 6: Reference Resources
- **`repositories`**: `id (PK slug)`, `name`, `owner`, `url (UNIQUE, canonical)`, `description`, `languages_json`, `frameworks_json`, `license`, `stars`, `forks`, `verification_level (L0..L4)`, `provenance_status`, `requires_paid_api (BOOL)`, `security_notes`, `last_repo_update_at`, `last_checked_at`, `is_link_healthy (BOOL)`.
- **`datasets`**: `id (PK slug)`, `name`, `source_platform`, `url (UNIQUE, canonical)`, `format`, `size_label`, `license`, `access_restrictions`, `privacy_notes`, `synthetic_alternative`, `preprocessing_notes`, `known_biases`, `verification_level`, `is_link_healthy (BOOL)`.
- **`research_papers`**: `id (PK slug)`, `title`, `authors_json`, `venue`, `year`, `url (UNIQUE, canonical)`, `doi_or_arxiv`, `summary`, `applied_opportunities_json`, `is_link_healthy (BOOL)`.

### Group 7: Many-to-Many Junction Tables
- `use_case_industries (use_case_id, industry_id)`
- `use_case_functions (use_case_id, business_function_id)`
- `use_case_technologies (use_case_id, technology_id)`
- `use_case_algorithms (use_case_id, algorithm_id)`
- `use_case_patterns (use_case_id, pattern_id, is_primary)`
- `use_case_frameworks (use_case_id, framework_id, is_recommended)`
- `use_case_resources (use_case_id, resource_type [repository|dataset|paper], resource_id, usage_note)`
- `use_case_related (use_case_id, related_use_case_id)`

### Group 8: Opportunity Assessments
- **`opportunity_assessments`**: `id (PK UUID)`, `user_id (FK, nullable)`, `input_type`, `input_payload_json`, `recommended_approach`, `is_ai_recommended (BOOL)`, `rationale`, `dimension_scores_json`, `weights_json`, `weighted_total (FLOAT)`, `regulatory_gates_json`, `matched_use_case_ids_json`, `is_ai_enriched (BOOL)`, `created_at`.

### Group 9: Engineering Workspace Projects
- **`projects`**: `id (PK UUID)`, `tenant_id`, `owner_id`, `use_case_id (FK, nullable)`, `assessment_id (FK, nullable)`, `name`, `scope (poc|mvp|research|enterprise)`, `constraints_json`, `selected_stack_json`, `status (planning|building|evaluating|ready)`, `created_at`, `updated_at`.
- **`project_documents`**: `id (PK UUID)`, `project_id (FK)`, `doc_code (DOC-01..DOC-14)`, `title`, `content_markdown`, `provenance_status (template|human_edited|ai_generated)`, `version`, `updated_at`. `UNIQUE(project_id, doc_code)`.
- **`project_tasks`**: `id (PK UUID)`, `project_id (FK)`, `phase`, `title`, `acceptance_criteria`, `status (todo|in_progress|done|blocked)`, `sort_order`.

### Group 10: AI Evaluation & Testing Lab
- **`evaluation_cases`**: `id (PK UUID)`, `use_case_id (FK, nullable)`, `project_id (FK, nullable)`, `case_type (standard|refusal|missing_source|contradictory|adversarial)`, `input_payload`, `expected_shape`, `failure_that_matters`, `is_blocking (BOOL)`.
- **`evaluation_experiments`**: `id (PK UUID)`, `project_id (FK, nullable)`, `use_case_id (FK, nullable)`, `name`, `model_name`, `temperature (FLOAT, nullable)`, `baseline_name`, `execution_type (CHECK: real|simulated)`, `blocking_failure_occurred (BOOL)`, `deployment_decision (pending|approved|blocked)`, `created_at`.
- **`evaluation_results`**: `id (PK UUID)`, `experiment_id (FK)`, `layer (data|model|retrieval|generation|agent|security|system|business)`, `metric_name`, `measured_value (FLOAT)`, `target_bar`, `passed (BOOL)`, `notes`.

### Group 11: Learning Roadmaps
- **`learning_paths`**: `id (PK slug)`, `path_type (layer|role)`, `title`, `target_role`, `order_index`, `summary`, `prerequisites_json`.
- **`learning_modules`**: `id (PK slug)`, `learning_path_id (FK)`, `title`, `order_index`, `topics_json`, `linked_use_case_ids_json`, `linked_algorithm_ids_json`.

### Group 12: Users & Personalization
- **`users`**: `id (PK UUID)`, `external_sub (UNIQUE, nullable)`, `email`, `display_name`, `role (viewer|contributor|reviewer|admin)`, `tenant_id`, `created_at`.
- **`bookmarks`**: `id (PK UUID)`, `user_id (FK)`, `entity_type`, `entity_id`, `created_at`. `UNIQUE(user_id, entity_type, entity_id)`.

### Group 13: Governance & Ingestion
- **`ingestion_jobs`**: `id (PK UUID)`, `source_type (github|dataset|paper)`, `source_url`, `status (queued|running|completed|failed)`, `items_found`, `items_staged`, `items_deduped`, `error_message`, `started_at`, `completed_at`.
- **`review_queue_items`**: `id (PK UUID)`, `ingestion_job_id (FK, nullable)`, `entity_type`, `candidate_id`, `payload_json`, `validation_errors_json`, `provenance_status`, `review_status (pending|approved|rejected|revision_requested)`, `reviewer_id (FK, nullable)`, `review_notes`, `created_at`, `reviewed_at`.
- **`audit_logs`**: `id (PK UUID)`, `actor_id`, `action`, `entity_type`, `entity_id`, `before_hash`, `after_hash`, `metadata_json`, `created_at`. (Append-only.)

---

## 4. SQLite FTS5 Search Index Design

A unified FTS5 virtual table powers sub-100ms global keyword search across all knowledge entities:

```sql
CREATE VIRTUAL TABLE search_index USING fts5(
    entity_type UNINDEXED,
    entity_id UNINDEXED,
    title,
    summary,
    keywords,        -- sector, industry, functions, patterns, technologies, trigger
    body,
    editorial_status UNINDEXED,
    tokenize = 'porter unicode61 remove_diacritics 2'
);
```

- Rebuilt/updated atomically by `backend/app/compiler/` whenever `knowledge/` compiles.
- Supports BM25 ranking (`bm25(search_index, 0, 0, 10.0, 5.0, 4.0, 1.0)`), prefix matching (`token*`), and highlighted snippets (`snippet(search_index, 3, '<mark>', '</mark>', '...', 24)`).
- When `DATABASE_URL` switches to PostgreSQL 16, `PostgresHybridSearchBackend` uses `tsvector` + optional `pgvector` (`vector(768)` / `vector(1536)`) with Reciprocal Rank Fusion (RRF).

---

## 5. Indexing & Backup Strategy

- **Mandatory B-Tree Indexes**: `(primary_industry_id, primary_sector_id)`, `(editorial_status, completeness_tier)`, `(difficulty, sensitivity)`, `repositories(url)`, `datasets(url)`, `review_queue_items(review_status, created_at)`, `audit_logs(entity_type, entity_id, created_at)`.
- **SQLite Safe Backup**: Never copy raw `.db` files while active WAL writes occur; use SQLite Online Backup API (`sqlite3 data/atlas.db ".backup 'backups/atlas-YYYYMMDD.db'"`).
