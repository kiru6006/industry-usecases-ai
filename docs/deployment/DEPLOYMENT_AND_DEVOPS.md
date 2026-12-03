# Deployment, Local Development & DevOps Specification

> **Default Stack:** React 19 (Vite) + Python 3.12 (FastAPI / Uvicorn) + SQLite (WAL + FTS5).
> **Containerization & CI:** Docker Compose + GitHub Actions.
> **Parent Blueprint:** [docs/IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md)

---

## 1. Local Development (Zero-Container, Zero-API-Key Default)

An engineer must be able to run the complete platform locally in under 3 minutes without Docker or paid LLM keys:

1. **Environment Config**: Copy `.env.example` → `.env` with safe defaults:
   ```env
   DATABASE_URL=sqlite:///./data/atlas.db
   AUTH_MODE=local
   LLM_PROVIDER=none
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=qwen2.5:7b-instruct
   CORS_ORIGINS=http://localhost:5173
   ```
2. **Knowledge Validation & Compilation**:
   ```bash
   python scripts/validate_knowledge.py
   alembic -c backend/alembic.ini upgrade head
   python scripts/compile_knowledge.py
   ```
3. **Backend Server**:
   ```bash
   uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
   ```
4. **Frontend Dev Server**:
   ```bash
   npm --prefix frontend run dev   # http://localhost:5173 (proxies /api -> :8000)
   ```

---

## 2. Containerized Deployment (`docker-compose.yml`)

### 2.1 Default Profile (SQLite + FastAPI + Nginx/React)
- **`backend`**: Multi-stage Python 3.12-slim image running `alembic upgrade head`, `compile_knowledge.py`, and `uvicorn app.main:app --workers 1` (single-writer SQLite WAL optimal configuration with async I/O). Mounts persistent volume `./data:/app/data` for `atlas.db`.
- **`frontend`**: Multi-stage Node 22 build → `nginx:alpine` serving static Vite bundle + reverse-proxying `/api/` to `backend:8000` with security headers (`CSP`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`).

### 2.2 Optional Profiles
- **`--profile ollama`**: Adds local Ollama container for zero-cost offline LLM enrichment.
- **`--profile postgres`**: Swaps SQLite for `pgvector/pgvector:pg16` for multi-worker horizontal scaling and vector hybrid search (`DATABASE_URL=postgresql+psycopg://...`).

---

## 3. GitHub Actions CI/CD Workflows (`.github/workflows/`)

| Workflow | Trigger | Checks Executed |
|---|---|---|
| `ci-knowledge.yml` | PRs touching `knowledge/`, `templates/`, `docs/TAXONOMY.md` | `validate_knowledge.py` (JSON Schema + 10 SPEC rules + 10 domain rules) + `check_links.py` (changed URLs) + compile dry-run into temp SQLite DB. |
| `ci-backend.yml` | PRs touching `backend/`, `scripts/` | `ruff check`, `mypy app`, `alembic upgrade head` on fresh SQLite, `pytest --cov=app --cov-fail-under=85`, `bandit -r app`, `pip-audit`. |
| `ci-frontend.yml` | PRs touching `frontend/` | `tsc --noEmit`, `eslint`, `vitest run`, `vite build`, `npm audit --audit-level=high`. |
| `ci-e2e.yml` | Main branch & release PRs | Builds full stack via Docker Compose, runs Playwright E2E suite (desktop + mobile) + `axe-core` WCAG 2.2 AA audit + Trivy image scan. |

---

## 4. Operations, Backup & Disaster Recovery (SQLite)

### 4.1 Automated SQLite Backup Runbook
Because SQLite runs in WAL mode, backups MUST use the SQLite Online Backup API (never `cp atlas.db`):

```bash
# Safe point-in-time hot backup
sqlite3 data/atlas.db ".backup 'backups/atlas-$(date -u +%Y%m%dT%H%M%SZ).db'"

# Integrity verification
sqlite3 backups/atlas-latest.db "PRAGMA integrity_check;"
```

### 4.2 Recovery & Knowledge Rebuild
- **Catalog Data (`knowledge/`)**: 100% recoverable from Git by running `python scripts/compile_knowledge.py` against a clean migrated database.
- **Dynamic User/Workspace Data**: Restored from the latest verified SQLite backup snapshot; tested quarterly (and before every major release) via automated restore test in `docs/release/`.

### 4.3 Observability
- Structured JSON logs via `structlog` (`request_id`, `route`, `status_code`, `duration_ms`, `llm_tokens`).
- Optional OpenTelemetry OTLP exporter (`OTEL_EXPORTER_OTLP_ENDPOINT`) and optional Langfuse tracing when `LLM_PROVIDER != none`.
- Scheduled weekly link-freshness job (`APScheduler`) flags dead external GitHub/dataset URLs as `outdated` in `review_queue_items`.
