# REST & Streaming API Specification (`/api/v1`)

> **Framework:** FastAPI (OpenAPI 3.1 auto-generated at `/openapi.json`, interactive docs at `/docs`).
> **Parent Blueprint:** [docs/IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md)

---

## 1. Global API Conventions

- **Base Path**: `/api/v1`
- **Content Type**: `application/json` (UTF-8); `text/event-stream` for optional LLM streaming endpoints.
- **Pagination Envelope** (all list endpoints):
  ```json
  {
    "items": [],
    "total": 42,
    "limit": 20,
    "offset": 0
  }
  ```
- **Error Format (RFC 7807 Problem Details)**:
  ```json
  {
    "type": "https://industry-agent-studio/errors/policy-violation",
    "title": "Dossier Policy Validation Failed",
    "status": 422,
    "detail": "writes is non-empty without a matching human_gates entry.",
    "instance": "/api/v1/admin/validate",
    "errors": [{"rule": "SPEC-RULE-03", "field": "boundary.human_gates", "message": "..."}]
  }
  ```
- **Caching**: Compiled read-only catalog endpoints return weak `ETag` headers derived from the knowledge compile hash (`If-None-Match` → `304 Not Modified`).
- **Rate Limiting**: `slowapi` default `120 req/min` per IP on read endpoints, `20 req/min` on AI/ingestion endpoints.
- **Authentication**:
  - `AUTH_MODE=local` (default): Injects default local admin principal; zero login barrier.
  - `AUTH_MODE=oidc`: Validates Bearer JWT (`Authorization: Bearer <token>`) and enforces RBAC (`viewer`, `contributor`, `reviewer`, `admin`).

---

## 2. Endpoint Reference

### 2.1 System & Health
| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| `GET` | `/api/v1/health` | Public | Liveness, SQLite WAL status, knowledge compile hash, `llm_provider` capability flag (`none\|ollama\|cloud`). |

### 2.2 Catalog & Multidirectional Discovery (P0)
| Method | Endpoint | Query Params | Purpose |
|---|---|---|---|
| `GET` | `/api/v1/industries` | `search`, `limit`, `offset` | List all configured industries with sector & use-case counts. |
| `GET` | `/api/v1/industries/{slug}` | — | Full 12-section industry intelligence + sectors, stakeholders, processes, use cases. |
| `GET` | `/api/v1/sectors` | `industry`, `sensitivity`, `pattern` | List sectors with buyer, system of record, first job, week-one boundary. |
| `GET` | `/api/v1/business-functions` | — | List 18 cross-industry business functions with mapped use-case counts. |
| `GET` | `/api/v1/processes` | `industry`, `sector`, `function`, `search` | Business process explorer with linked problems and use cases. |
| `GET` | `/api/v1/use-cases` | `industry`, `sector`, `function`, `pattern`, `technology`, `algorithm`, `framework`, `difficulty`, `sensitivity`, `tier`, `status`, `sort`, `limit`, `offset` | Faceted use-case catalog. Default `status` excludes `draft`. |
| `GET` | `/api/v1/use-cases/{id}` | — | Complete unified use-case dossier/blueprint (all 12 tabs + version history). |
| `GET` | `/api/v1/use-cases/compare` | `ids=id1,id2,...` (2–4 IDs) | Side-by-side structured comparison payload. |
| `GET` | `/api/v1/search` | `q`, `types` (`use_case,industry,sector,algorithm,pattern,repository,dataset`), `limit` | Global ranked FTS5 (or hybrid) search with highlighted snippets. |

### 2.3 AI Knowledge & Reference Libraries (P0/P1)
| Method | Endpoint | Query Params | Purpose |
|---|---|---|---|
| `GET` | `/api/v1/technologies` | — | 12 AI technology categories + algorithm counts. |
| `GET` | `/api/v1/algorithms` | `technology`, `problem_category`, `search` | Algorithm library list. |
| `GET` | `/api/v1/algorithms/{slug}` | — | Full algorithm knowledge page + linked datasets & use cases. |
| `GET` | `/api/v1/architectures` | `category`, `agent_topology_slug` | 18 reusable architecture patterns (including 8 `SPEC.md` agentic patterns). |
| `GET` | `/api/v1/architectures/{slug}` | — | Pattern detail, Mermaid/React Flow graph spec, failure modes, linked use cases. |
| `GET` | `/api/v1/frameworks` | `category`, `language` | Controlled framework & tool comparison registry. |
| `GET` | `/api/v1/repositories` | `industry`, `framework`, `verification_level`, `requires_paid_api`, `search` | GitHub repository intelligence with L0–L4 badges & license info. |
| `GET` | `/api/v1/datasets` | `industry`, `format`, `license`, `search` | Dataset explorer with provenance, privacy & synthetic alternatives. |
| `GET` | `/api/v1/papers` | `technology`, `year`, `search` | Verified research paper library. |

### 2.4 AI Opportunity Finder & Feasibility Engine (P1)
| Method | Endpoint | Body / Response | Purpose |
|---|---|---|---|
| `POST` | `/api/v1/ai/assess` | `{industry, process, problem, is_deterministic, data_type, reversibility}` | Deterministic AI Necessity Decision Matrix (can return `is_ai_recommended: false` with Rule Engine/SQL/RPA recommendation). |
| `POST` | `/api/v1/ai/discover` | `{input_type, text, industry?, stream?: bool}` | Matches catalog use cases + optional SSE-streamed LLM opportunity decomposition. |
| `POST` | `/api/v1/ai/feasibility` | `{industry, dimensions: {...}, regulatory_flags: [...]}` | Weighted feasibility score + independent regulatory approval-gate flags; persists assessment. |
| `GET` | `/api/v1/ai/feasibility/weights` | `industry?` | Returns default or industry-configured scoring weights. |

### 2.5 Engineering Workspace & Specification Generator (P1)
| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/projects` | Create engineering project from a `use_case_id` or `assessment_id` with scope & constraints. |
| `GET` | `/api/v1/projects`, `/api/v1/projects/{id}` | List / retrieve workspace projects with documents and tasks. |
| `PATCH` | `/api/v1/projects/{id}` | Update scope, constraints, architecture choices, or status. |
| `POST` | `/api/v1/projects/{id}/specifications` | Deterministically generate all 14 documents (`DOC-01..DOC-14`), with optional `enrich_with_llm: true` (SSE). |
| `PUT` | `/api/v1/projects/{id}/documents/{doc_code}` | Save human edits to any `DOC-01..DOC-14` document (increments version, marks `human_edited`). |
| `POST/PATCH` | `/api/v1/projects/{id}/tasks` | Create or update implementation phase tasks & acceptance checks. |
| `GET` | `/api/v1/projects/{id}/export` | `?format=zip\|markdown\|json\|coding-kit` — Downloads full spec bundle, `CLAUDE.md`, `AGENTS.md`, and `metadata.yaml`. |

### 2.6 AI Evaluation Lab & Learning Roadmaps (P1)
| Method | Endpoint | Purpose |
|---|---|---|
| `GET/POST` | `/api/v1/evaluations/cases` | Manage golden-set test cases (standard, refusal, missing-source, blocking failures). |
| `GET/POST` | `/api/v1/evaluations/experiments` | Record evaluation experiment runs (`execution_type: real\|simulated`, model, temp, baseline, metrics). Auto-computes `blocked` if blocking failure occurred. |
| `GET` | `/api/v1/learning-paths` | List 8-layer curriculum and 9 role-based roadmaps with linked catalog projects. |
| `GET/POST/DELETE` | `/api/v1/bookmarks` | User bookmarks across use cases, repos, datasets, and learning paths. |

### 2.7 Governance & Administration (P0/P1 — `reviewer` / `admin` role)
| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/admin/validate` | Run JSON Schema + 10 `SPEC.md` rules + 10 domain rules on a submitted dossier YAML/Markdown payload. |
| `POST` | `/api/v1/admin/compile` | Trigger deterministic `knowledge/` → SQLite recompile & FTS5 refresh. |
| `POST` | `/api/v1/admin/ingestion` | Trigger authorized GitHub/dataset ingestion job (stages to review queue only). |
| `GET` | `/api/v1/admin/reviews` | List staged `review_queue_items` filtered by `review_status`. |
| `POST` | `/api/v1/admin/reviews/{id}/decision` | Approve, reject, or request revision; logs immutable `audit_logs` entry. |
| `GET` | `/api/v1/admin/audit-logs` | Paginated append-only governance audit trail. |
