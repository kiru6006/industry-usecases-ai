# 04 — Security, AI Governance, Local Dev & DevOps

> **Standards Alignment:** OWASP Top 10 for LLM Applications · OWASP ASVS L2 · NIST AI RMF 1.0
> **Default Runtime:** SQLite WAL + FastAPI/Uvicorn + React/Vite (zero containers, zero paid API keys required locally)

---

## 1. Threat Model & Mandatory Controls

| # | Threat | Control | Automated Verification |
|---|---|---|---|
| T1 | **Prompt Injection via Ingestion** | Wrap untrusted GitHub READMEs / SOPs in `<untrusted_source>` delimiters; strict Pydantic output schemas; zero tool-calling during ingestion; stage to `review_queue`. | Prompt-injection regression tests in `test_ingestion.py`. |
| T2 | **Stored XSS via Markdown** | Render Markdown via `react-markdown` + `rehype-sanitize` strict allowlist; enforce `CSP` headers. | Playwright XSS payload sanitization test. |
| T3 | **Unsafe Code Execution** | Backend **never** executes ingested repo code. Level 3 verification runs strictly in ephemeral, network-isolated Docker containers (`--read-only --cap-drop=ALL`). | CI static check forbidding `exec`/`subprocess` on ingested data. |
| T4 | **Silent AI Hallucination Promotion** | Mandatory `provenance_status` + `verification_level` (`L0`–`L4`); automated HTTP link checks; human approval required to promote `ai_generated`. | Backend state-machine tests blocking direct `ai_generated → source_verified`. |
| T5 | **Secret Exposure** | Keys server-side only via `.env` (gitignored); `structlog` redacts `*_KEY`, `*_TOKEN`, `Authorization`. | CI secret scan (`gitleaks`). |
| T6 | **Uncontrolled LLM Cost / DoS** | `LLM_PROVIDER=none` default; `slowapi` rate limits; hard `max_tokens`, 30s timeout, concurrency semaphore. | Rate-limit & budget unit tests. |
| T7 | **Cross-Tenant Leakage (OIDC Mode)** | All workspace/assessment/bookmark queries scoped by `(tenant_id, owner_id)`. | RBAC & tenant isolation integration tests. |
| T8 | **Dependency Vulnerabilities** | Pinned lockfiles; CI runs `bandit`, `pip-audit`, `npm audit`, and Trivy. | Automated CI security workflows. |

---

## 2. Verification Levels, Provenance & Domain Safety Rules

### 2.1 Verification Levels (`L0`–`L4`)
- **L0 Discovered**: Canonical URL identified; unreviewed.
- **L1 Documented**: README, stack, and license reviewed by human.
- **L2 Code Reviewed**: Source structure, dependencies, and boundaries inspected.
- **L3 Execution Verified**: Executed in isolated sandbox with recorded results.
- **L4 Engineering Validated**: Automated tests, golden-set eval, and security checks verified.

**Provenance Tags**: `source_verified` · `expert_reviewed` · `ai_generated` · `execution_verified` · `illustrative` · `outdated` · `unverified`.

### 2.2 Ten Executable Industry Domain Safety Rules (Policy-as-Code)
Enforced in CI (`scripts/validate_knowledge.py`) and Admin API (`POST /api/v1/admin/validate`):
1. **`regulated` (Any Industry)**: Synthetic dataset mandatory; human gate on every outward action; non-empty `controls.regulations`.
2. **Healthcare**: No clinical diagnosis, prescribing, or live EHR writes in week-one slice; patient text is draft-only for clinician approval.
3. **Finance**: No autonomous trading/funds movement in on-ramp dossiers; no buy/sell advice; MNPI forbidden in demo prompts.
4. **Legal**: Citation spans mandatory; never declare "safe to sign" or make privilege calls.
5. **Human Resources**: Evidence citation only; no hiring-decision ranking; no protected-class inference.
6. **Education**: Grounded in supplied course material; no automated grading or student-record exposure (FERPA).
7. **Real Estate**: Fair-housing compliance; no steering language or demographic inference.
8. **Cybersecurity**: Defensive-only (alert grouping, policy gaps, boundary review); exploit payloads and offensive playbooks rejected.
9. **Safety-Critical Control (Energy/Manufacturing/Transportation)**: No setpoint, protection-setting, or live dispatch writes in week-one slice.
10. **Payments/Identity & Browser (`ui-operator`)**: PCI/IDs/credentials in `prompt_forbidden`; browser automation restricted to local fixture dry-run.

---

## 3. Local Development (Zero-Container, Zero-Key Default)

```env
# .env.example
DATABASE_URL=sqlite:///./data/atlas.db
AUTH_MODE=local
LLM_PROVIDER=none
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b-instruct
CORS_ORIGINS=http://localhost:5173
```

```bash
# 1. Validate knowledge & compile SQLite DB
python scripts/validate_knowledge.py
alembic -c backend/alembic.ini upgrade head
python scripts/compile_knowledge.py

# 2. Run FastAPI backend & React/Vite frontend
uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
npm --prefix frontend run dev
```

---

## 4. Docker Compose, CI/CD & SQLite Backup Runbook

### 4.1 Docker Compose Profiles
- **Default**: `backend` (Python 3.12-slim, Uvicorn single-writer WAL mode, persistent `./data:/app/data`) + `frontend` (`nginx:alpine` static SPA + `/api/` reverse proxy + CSP headers).
- **`--profile ollama`**: Adds local Ollama container for zero-cost offline LLM enrichment.
- **`--profile postgres`**: Swaps SQLite for `pgvector/pgvector:pg16` for multi-worker production scaling.

### 4.2 GitHub Actions Workflows (`.github/workflows/`)
- `ci-knowledge.yml`: JSON Schema + 10 SPEC rules + 10 domain rules + link checker + temp SQLite compile dry-run.
- `ci-backend.yml`: `ruff`, `mypy`, fresh Alembic migration, `pytest --cov=app --cov-fail-under=85`, `bandit`, `pip-audit`.
- `ci-frontend.yml`: `tsc --noEmit`, `eslint`, `vitest`, `vite build`, `npm audit`.
- `ci-e2e.yml`: Docker Compose full stack + Playwright E2E (desktop/mobile) + `axe-core` WCAG 2.2 AA + Trivy scan.

### 4.3 SQLite Hot Backup & Recovery
Never copy raw `.db` files under active WAL writes; use SQLite Online Backup API:
```bash
sqlite3 data/atlas.db ".backup 'backups/atlas-$(date -u +%Y%m%dT%H%M%SZ).db'"
sqlite3 backups/atlas-latest.db "PRAGMA integrity_check;"
```
Catalog data (`knowledge/`) is 100% rebuildable from Git via `compile_knowledge.py`. Dynamic workspace/evaluation/audit data is restored from verified SQLite snapshots.
