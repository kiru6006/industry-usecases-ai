# Industry Agent Studio (AI UseCase Atlas)

An industry-oriented AI Use Case Intelligence and Engineering Platform — uniting **Git-first, safety-hardened engineering dossiers** with a **compiled relational discovery and workspace platform**. Every use case defines the business job, system boundary, AI suitability (including when *not* to use AI), agent/ML pattern, human gates, evaluation bar, and week-one slice.

**Default Tech Stack:** React 19 (TypeScript, Vite, Tailwind CSS, shadcn/ui) · Python 3.12 (FastAPI, SQLAlchemy 2.0, Pydantic v2) · SQLite (WAL + FTS5 default; PostgreSQL + pgvector optional scale-up).

## Documentation Map

Read in order:

| # | Document | Covers |
|---|---|---|
| **01** | [docs/01-product-spec-and-prd.md](docs/01-product-spec-and-prd.md) | Unified product spec, 16 modules, 12 AI tech categories, 18 patterns (8 agent topologies), 10 dossier rules, and 30-min engineer start guide |
| **02** | [docs/02-industry-taxonomy.md](docs/02-industry-taxonomy.md) | 30 configurable industries, 61+ canonical sectors (buyers, systems of record, sensitivity, first jobs), and 18 cross-industry business functions |
| **03** | [docs/03-system-architecture-and-stack.md](docs/03-system-architecture-and-stack.md) | Full-stack architecture: React 19 frontend, FastAPI modular monolith, SQLite WAL + FTS5 schema (13 entity groups), and `/api/v1/*` REST/SSE API |
| **04** | [docs/04-security-governance-and-devops.md](docs/04-security-governance-and-devops.md) | OWASP LLM / NIST AI RMF threat model, L0–L4 verification, 10 domain safety rules, zero-key local dev, Docker Compose, CI/CD, SQLite backup |
| **05** | [docs/05-implementation-plan.md](docs/05-implementation-plan.md) | Architecture Decision Records (ADRs), 8 testable implementation phases (Phases 0–7), content seeding waves, and risk register |

## Authoring Templates

- [templates/use-case.md](templates/use-case.md) — Canonical dossier template (copy for every build-ready use case)
- [templates/use-case.schema.yaml](templates/use-case.schema.yaml) — Front-matter schema reference (formalized into JSON Schema 2020-12 in Phase 0)

## Reference Source Catalogs

Three public catalogs informed the industry map, framework vocabulary, and capability patterns (this repo writes original dossiers and does not vendor upstream text):

- [ashishpatel26/500-AI-Agents-Projects](https://github.com/ashishpatel26/500-AI-Agents-Projects) — framework tags, difficulty, and 5-file runnable agent shape (`metadata.yaml`).
- [NageshMashette/AwesomeAIAgentUseCases](https://github.com/NageshMashette/AwesomeAIAgentUseCases) — flagship use case map across industries.
- [fetchai/innovation-lab-examples](https://github.com/fetchai/innovation-lab-examples) — capability axis: uAgents, A2A, MCP, payments, RAG, browser dry-runs.

## Repository Layout

```text
README.md
docs/
├── 01-product-spec-and-prd.md
├── 02-industry-taxonomy.md
├── 03-system-architecture-and-stack.md
├── 04-security-governance-and-devops.md
└── 05-implementation-plan.md
templates/
├── use-case.md
└── use-case.schema.yaml
```

## Quick Start (Zero Paid API Keys)

```bash
# 1. Validate knowledge & compile SQLite WAL + FTS5 database
uv sync
uv run python scripts/validate_knowledge.py
uv run python scripts/compile_knowledge.py

# 2. Start FastAPI backend (http://127.0.0.1:8000/docs)
uv run uvicorn backend.app.main:app --reload --port 8000

# 3. Start React 19 + Vite frontend (http://localhost:5173)
npm --prefix frontend install
npm --prefix frontend run dev
```

Or run containerized via Docker Compose (`http://localhost:8080`):
```bash
docker compose up --build
```

## Status

Phases 0–7 implemented and verified: Git-first knowledge lake + JSON Schema 2020-12 Policy Validator, FastAPI modular monolith + SQLite WAL/FTS5, React 19 P0–P1 SPA (Industries, 12-Tab Dossiers, Compare, Technologies, Architectures, GitHub Repos, Datasets, AI Opportunity Finder, Engineering Workspace `DOC-01..14` + ZIP exporter, 8-Layer Evaluation Lab, Learning Roadmaps, Admin Review Queue), Docker Compose, and GitHub Actions CI.
