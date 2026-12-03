# Backend Architecture Specification — Python 3.12 + FastAPI Modular Monolith

> **Stack:** Python 3.12+, FastAPI, SQLAlchemy 2.0 (sync/async), Pydantic v2, Alembic, SQLite (default, WAL + FTS5), `httpx`, `jsonschema`, `PyYAML`, `APScheduler`, `slowapi`, `structlog`, Pytest, Ruff, Mypy.
> **Parent Blueprint:** [docs/IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md)

---

## 1. Architectural Pattern: Modular Monolith with Dual-Plane CQRS

The backend is a **single deployable FastAPI service** organized into strictly bounded domain modules. It separates:

1. **Authoritative Content Compilation (Git → SQLite)**: `app/compiler/` reads `knowledge/` (Markdown + YAML/JSON), validates every file against JSON Schema 2020-12 and the Policy Engine, computes SHA-256 content hashes, and upserts idempotently into SQLite.
2. **Operational & Intelligence Runtime (HTTP/SSE → Domain Modules → SQLite)**: Serves fast read queries, deterministic rule engines (AI Suitability, Feasibility Scoring, Template Spec Generation), optional LLM enrichment, and human-gated ingestion/review workflows.

```mermaid
flowchart TD
    HTTP["HTTP / SSE Requests (/api/v1/*)"] --> MW["Middleware: RequestID, CORS, RateLimit, Auth (local|oidc), ErrorHandler"]
    MW --> Routers["FastAPI Routers (Thin Transport Layer)"]
    Routers --> Services["Domain Services (catalog, finder, workspace, evaluation, learning, governance, ingestion)"]
    Services --> Repos["SQLAlchemy 2.0 Repositories"]
    Services --> Search["SearchBackend (SQLite FTS5 default | Postgres FTS/pgvector)"]
    Services --> Policy["Policy-as-Code Validator (10 SPEC Rules + 10 Domain Rules)"]
    Services --> LLM["Provider-Independent LLM Adapter (none | ollama | openai | anthropic | gemini)"]
    Repos --> DB[("SQLite WAL (Default)")]
```

---

## 2. Module Boundaries & Responsibilities

| Module (`backend/app/...`) | Responsibility | Key Invariants |
|---|---|---|
| `core/` | Settings (`pydantic-settings`), DB engine/session factory, `AUTH_MODE=local\|oidc`, RFC 7807 exception handlers, `structlog` JSON logging, rate limiter. | Never hardcode secrets; `AUTH_MODE=local` works out of the box with zero setup. |
| `compiler/` | Parses `knowledge/` YAML + Markdown front matter, validates schemas, resolves foreign slugs, computes SHA-256 hashes, updates SQLite + FTS5 index, snapshots `use_case_versions`. | Strictly idempotent; rejects broken foreign references or duplicate IDs; atomic transaction per compile run. |
| `governance/` | Executable Policy-as-Code validator (`SPEC.md` 10 rules + 10 industry domain rules), review queue state machine, immutable `audit_logs`. | `ai_generated` cannot auto-transition to `source_verified` or `expert_reviewed`; material boundary/eval diff demotes `ready → review`. |
| `search/` | `SearchBackend` protocol with `SQLiteFTS5SearchBackend` (default) and `PostgresHybridSearchBackend` (optional scale-up). | Cross-entity ranked search (`industries`, `sectors`, `processes`, `use_cases`, `technologies`, `algorithms`, `patterns`, `repositories`, `datasets`) with P95 <500 ms. |
| `modules/catalog/` | Read-only faceted discovery APIs for industries, sectors, functions, processes, use cases, technologies, algorithms, patterns, frameworks, repos, datasets, papers. | Hides `draft` use cases by default unless explicitly requested by reviewer/admin. |
| `modules/finder/` | Deterministic AI Necessity Decision Matrix (`no-ai` first!), configurable 6-dimension Feasibility Calculator with independent regulatory hard-gates, optional LLM problem decomposer. | Always capable of recommending Rule Engine / SQL / RPA over AI. |
| `modules/workspace/` | Engineering project CRUD, deterministic `DOC-01..DOC-14` template generator, optional LLM doc enrichment, AI Coding Assistant Context Kit exporter (`CLAUDE.md`, `AGENTS.md`, `metadata.yaml` ZIP). | Propagates industry domain safety rules into `DOC-09` and `DOC-13` automatically. |
| `modules/evaluation/` | Golden-set management, 8-layer evaluation templates, experiment run tracker, baseline comparisons, deployment readiness gate. | Blocks deployment approval if `failure_that_blocks_demo` occurred; strictly tags `real` vs `simulated`. |
| `modules/learning/` | 8-layer curriculum & 9 role-based roadmaps with prerequisite graph resolution against live catalog use cases. | Zero dead links to non-existent use cases. |
| `ingestion/` | GitHub API collector (ETag + rate-limit aware), deterministic README/`metadata.yaml` parser, URL canonicalizer & liveness checker, deduplicator, APScheduler refresh jobs. | Treats all external content as untrusted; stages exclusively to `review_queue_items`. |
| `ai/` | `LLMProvider` abstraction (`DisabledProvider`, `OllamaProvider`, `OpenAIProvider`, `AnthropicProvider`, `GeminiProvider`), prompt templates with `<untrusted_source>` delimiters, token budgets, SSE streaming. | Default `LLM_PROVIDER=none`; platform never executes target use-case agents. |

---

## 3. Policy-as-Code Validator (`backend/app/governance/validator.py`)

Runs identically in **CLI/CI** (`scripts/validate_knowledge.py`) and **Backend Admin API** (`POST /api/v1/admin/validate`):

1. **Structural Validation**: Validates front matter/YAML against `knowledge/schemas/*.schema.json` (JSON Schema Draft 2020-12, `additionalProperties: false`).
2. **10 Cross-Field Invariants (`SPEC.md`)**:
   - `primary_industry` & `primary_sector` exist in `knowledge/taxonomy/`.
   - For agentic dossiers, `patterns[0] == topology.type`, and every role mentioned in narrative exists in `topology.roles`.
   - Every entry in `boundary.writes` (including messaging, ticket creation, counterparty calls) maps to a `boundary.human_gates` entry.
   - `actors.approver == "none"` is rejected whenever `boundary.writes` is non-empty or outward messaging exists.
   - `data.prompt_forbidden` contains credentials/secrets and unnecessary regulated identifiers.
   - `evaluation.metrics` has ≥2 metrics (≥1 grounding/boundary + ≥1 task), specific `demo_bar` (rejects vague placeholders), and non-empty `failure_that_blocks_demo`.
   - `data.demo_dataset` rejects live production references (`production warehouse`, `live EHR`, etc.).
   - `week_one.non_goals` covers high-risk `boundary.out_of_scope` items.
   - `editorial_status` obeys `draft → review → ready` transitions.
   - `id` stability enforced; replacements require `supersedes`.
3. **10 Domain Safety Rules**:
   - `regulated` sensitivity mandates synthetic dataset + human gate on outward actions + non-empty `controls.regulations`.
   - Industry-specific guards for Healthcare, Finance, Legal, HR, Education, Real Estate, Cybersecurity (defensive-only), Safety-Critical Control (Energy/Manufacturing/Transportation), Payments/Identity, and Browser Automation (`ui-operator`).

---

## 4. Provider-Independent LLM Adapter (`backend/app/ai/`)

```python
class LLMProvider(Protocol):
    name: str
    async def generate_structured(self, prompt: PromptPackage, schema: type[T], *, max_tokens: int) -> T: ...
    async def stream_text(self, prompt: PromptPackage, *, max_tokens: int) -> AsyncIterator[str]: ...
```

- **Default (`LLM_PROVIDER=none`)**: Returns structured `FeatureDisabledError` only on explicitly AI-enriched endpoints while all deterministic endpoints remain 100% operational.
- **Local (`LLM_PROVIDER=ollama`)**: Connects to `OLLAMA_BASE_URL` (default `http://localhost:11434`) using `httpx.AsyncClient` with configurable model (`OLLAMA_MODEL`).
- **Cloud (`openai | anthropic | gemini`)**: Reads server-side API keys from environment variables only; enforces per-request timeout (30s), token budget ceiling, and retry with exponential backoff on 429/5xx.
- **Orchestration Rule**: Use plain Python functions and structured LLM calls by default. Introduce `LangGraph` **only** if a multi-step stateful workflow with branching/human-interrupt is genuinely required.

---

## 5. Directory Structure (`backend/`)

```text
backend/
├── pyproject.toml                  # Dependencies, ruff, mypy, pytest config
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
└── app/
    ├── main.py                     # FastAPI app factory, lifespan (SQLite pragmas, optional scheduler)
    ├── core/
    │   ├── config.py               # pydantic-settings (DATABASE_URL, AUTH_MODE, LLM_PROVIDER...)
    │   ├── database.py             # SQLAlchemy 2.0 engine + SQLite WAL/FK pragmas
    │   ├── auth.py                 # LocalAuth | OIDCAuth + RBAC dependencies
    │   ├── errors.py               # RFC 7807 Problem Details handlers
    │   └── logging.py              # structlog configuration
    ├── models/                     # SQLAlchemy 2.0 declarative models
    ├── schemas/                    # Pydantic v2 request/response DTOs
    ├── compiler/                   # Knowledge lake -> SQLite compiler
    ├── search/                     # FTS5 + optional Postgres/pgvector backends
    ├── governance/                 # Policy validator, domain rules, review workflow
    ├── modules/
    │   ├── catalog/                # router.py, service.py, repo.py
    │   ├── finder/                 # necessity.py, feasibility.py, router.py
    │   ├── workspace/              # doc_generator.py, kit_exporter.py, router.py
    │   ├── evaluation/             # router.py, service.py
    │   ├── learning/               # router.py, service.py
    │   └── admin/                  # router.py, service.py
    ├── ingestion/                  # github_client.py, parser.py, dedup.py, link_checker.py
    ├── ai/                         # provider.py, ollama.py, prompts.py, budgets.py
    └── tests/
        ├── conftest.py             # In-memory/temp SQLite fixtures + mock LLMProvider
        ├── test_validator.py       # All 10 SPEC rules + 10 domain rules negative tests
        ├── test_compiler.py        # Idempotency, hash diffing, versioning
        ├── test_search.py          # FTS5 ranking and facet filters
        ├── test_finder.py          # No-AI decision matrix + feasibility hard-gates
        ├── test_workspace.py       # DOC-01..DOC-14 generation + coding kit export
        ├── test_evaluation.py      # Blocking failure gate + real/simulated tagging
        └── test_ingestion.py       # Untrusted content parsing + dedup + review queue
```

---

## 6. Verification & Quality Gates

- `ruff check . && ruff format --check .` — 0 lint/format errors.
- `mypy app` — strict typing pass.
- `pytest --cov=app --cov-fail-under=85` — all unit, integration, contract, and negative safety tests pass against fresh SQLite DB.
