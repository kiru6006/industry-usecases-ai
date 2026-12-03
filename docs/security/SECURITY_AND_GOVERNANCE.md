# Security, Threat Model & AI Governance Specification

> **Standards Alignment:** OWASP Top 10 for LLM Applications, OWASP ASVS L2, NIST AI RMF 1.0, `docs/SPEC.md` Domain Rules.
> **Parent Blueprint:** [docs/IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md)

---

## 1. Security Posture & Core Principles

1. **Untrusted External Content**: Every GitHub repository README, `metadata.yaml`, dataset description, and user-uploaded SOP is treated as **untrusted data** — never executed on the host, never interpolated raw into HTML or system prompts.
2. **Human-in-the-Loop Governance**: No AI-generated draft or scraped GitHub entry may auto-publish as verified knowledge. Every outward/irreversible action in cataloged use cases requires a documented `human_gates` control.
3. **Zero Fabricated Evidence**: URLs, licenses, and evaluation metrics must carry verifiable provenance. Simulated/illustrative metrics are strictly separated from real execution results.
4. **Defensive-Only Catalog**: Offensive security payloads, exploit procedures, autonomous trading without sandbox/kill-switch, and autonomous clinical diagnosis are rejected by Policy-as-Code.

---

## 2. Threat Model & Concrete Controls

| # | Threat | Attack Vector | Mandatory Control | Verification |
|---|---|---|---|---|
| T1 | **Prompt Injection via Ingestion** | Malicious instructions hidden inside a GitHub README or uploaded SOP attempt to override extraction prompts or inject spam. | Wrap untrusted text in `<untrusted_source>` delimiters; use strict Pydantic structured output schemas; zero tool-calling permissions during ingestion; stage to `review_queue`. | Automated prompt-injection regression tests in `test_ingestion.py`. |
| T2 | **Stored XSS via Markdown** | Malicious `<script>` or `javascript:` links in ingested READMEs or workspace docs. | Render all Markdown via `react-markdown` + `rehype-sanitize` strict allowlist; enforce Content Security Policy (`CSP`) headers. | Playwright XSS payload sanitization test. |
| T3 | **Unsafe Code Execution** | Running untrusted third-party GitHub agents on the backend server. | Platform **never** executes ingested repo code on API host. Level 3 (`Execution verified`) verification runs only in ephemeral, network-isolated Docker sandboxes with `--read-only --cap-drop=ALL`. | Architecture boundary + CI check forbidding `subprocess`/`exec` on ingested content. |
| T4 | **Silent AI Hallucination Promotion** | AI-generated use-case draft or fabricated URL appears as verified engineering guidance. | Mandatory `provenance_status` (`ai_generated` vs `source_verified` vs `expert_reviewed`) + `verification_level` (`L0..L4`); automated HTTP liveness check; human approval required to promote. | Backend state-machine tests blocking direct `ai_generated → source_verified`. |
| T5 | **API Key & Secret Exposure** | LLM keys leaked to frontend bundle, logs, or Git repo. | Keys stored strictly server-side via env vars; `.env` gitignored; `structlog` redacts `*_KEY`, `*_TOKEN`, `Authorization` headers. | Pre-commit / CI secret scan (`gitleaks`). |
| T6 | **Uncontrolled LLM Cost / DoS** | Expensive streaming LLM requests abused to exhaust quotas. | `LLM_PROVIDER=none` default; per-IP `slowapi` rate limits; hard `max_tokens` ceiling, 30s timeout, and concurrency semaphore. | Load/rate-limit unit tests. |
| T7 | **Cross-Tenant Data Leakage** | User A reads User B's private Engineering Workspace or SOP uploads in multi-user OIDC mode. | Every `projects`, `opportunity_assessments`, and `bookmarks` query enforces `WHERE tenant_id = :ctx.tenant_id AND owner_id = :ctx.user_id`. | RBAC & tenant isolation integration tests. |
| T8 | **Supply Chain / Dependency Risk** | Vulnerable Python or npm packages. | Pinned lockfiles (`uv.lock`, `package-lock.json`); CI runs `pip-audit`, `bandit`, and `npm audit`. | Automated CI security workflow. |

---

## 3. Provenance & Verification Governance Model

### 3.1 Verification Levels (Repositories, Datasets & Use Cases)
| Level | Label | Requirement |
|---|---|---|
| **L0** | Discovered | Canonical URL identified; not yet reviewed. |
| **L1** | Documented | README, declared stack, and license reviewed by human. |
| **L2** | Code Reviewed | Source structure, dependencies, and safety boundaries inspected. |
| **L3** | Execution Verified | Executed in isolated sandbox with recorded outputs/metrics. |
| **L4** | Engineering Validated | Automated tests, golden-set evaluation, and security checks verified. |

### 3.2 Provenance Status Tags (Mandatory on Every Knowledge Entity)
`source_verified` | `expert_reviewed` | `ai_generated` | `execution_verified` | `illustrative` | `outdated` | `unverified`

---

## 4. Executable Domain Safety Matrix (Policy-as-Code)

Enforced by `backend/app/governance/validator.py` on every `dossier`-tier use case:

| Domain / Sensitivity | Hard Policy Rule |
|---|---|
| **`regulated` (Any Industry)** | `demo_dataset` must be synthetic; every outward write/message requires `human_gates`; `controls.regulations` must be non-empty. |
| **Healthcare** | No clinical diagnosis, prescribing, or live EHR writes in week-one slice; patient-facing text is draft-only for clinician approval. |
| **Finance** | No autonomous order execution or funds movement in on-ramp dossiers; no buy/sell advice; MNPI forbidden in demo prompts. |
| **Legal** | Citation spans mandatory; agent never declares "safe to sign" or makes legal privilege determinations. |
| **Human Resources** | Evidence citation only; no candidate ranking as a hiring decision; no protected-characteristic inference. |
| **Education** | Answers grounded in supplied course material; no automated grading or student-record exposure (FERPA). |
| **Real Estate** | Fair-housing compliance: no steering language or demographic inference. |
| **Cybersecurity** | Defensive-only (alert grouping, policy comparison, boundary review); exploit payloads and offensive playbooks rejected. |
| **Safety-Critical Control** | Energy, manufacturing, and transportation dossiers never write setpoints, protection settings, or live dispatch commands in week-one slice. |
| **Payments & Identity** | Card numbers (PCI), national IDs, and credentials must be listed in `data.prompt_forbidden`. |
| **Browser Automation (`ui-operator`)** | Week-one slice restricted to local fixture dry-run; live submission, payment, and production login require human confirmation. |
