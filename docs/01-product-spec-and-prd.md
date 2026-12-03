# 01 — Product Specification, Unified PRD & Engineer Guide

> **Status:** v1.0 (Unified Specification — merges and replaces `SPEC.md`, `ENGINEER-START.md`, `usecase-prd0.md`, and `usecase-spec.md`)
> **Default Stack:** React 19 (TypeScript, Vite, Tailwind CSS, shadcn/ui) · Python 3.12 (FastAPI, SQLAlchemy 2.0, Pydantic v2) · SQLite (WAL + FTS5 default; PostgreSQL + pgvector optional scale-up)
> **Companion Docs:** [02-industry-taxonomy.md](02-industry-taxonomy.md) · [03-system-architecture-and-stack.md](03-system-architecture-and-stack.md) · [04-security-governance-and-devops.md](04-security-governance-and-devops.md) · [05-implementation-plan.md](05-implementation-plan.md)

---

## 1. Vision, Audience & Core Principles

**Industry Agent Studio (AI UseCase Atlas)** is an industry-oriented AI Use Case Intelligence and Engineering Platform. It enables AI engineers, software developers, researchers, and engineering leaders to move from discovering an unfamiliar industry to understanding a real business problem, deciding whether AI is genuinely needed, and building a technically sound, evaluated solution.

The unit of value is an **executable engineering dossier / blueprint** — never a shallow GitHub link directory or marketing slogan.

### Target Audience
- Engineers choosing a first AI system inside an unfamiliar industry or sector.
- Domain engineers who know the sector and need the system boundary, agent/ML pattern, human gate, and evaluation bar.
- Reviewers and tech leads auditing whether a proposed AI use case is safe and specified well enough to build.

### Non-Negotiable Engineering Principles
1. **Business Problem Before AI**: Identify the process, stakeholder, and system of record before selecting models.
2. **No-AI Honesty**: Recommend conventional software (rule engines, SQL/BI, RPA, deterministic solvers) when AI is unnecessary. Never use LLM agents for deterministic tasks.
3. **Git-First Knowledge Separation**: Keep structured, schema-validated knowledge (`knowledge/`) strictly separate from application code (`frontend/`, `backend/`).
4. **Strict Provenance & Anti-Hallucination**: Maintain source attribution, verification levels (`L0`–`L4`), and version history. Never fabricate URLs, datasets, papers, or evaluation metrics. Clearly distinguish `ai_generated` drafts from `source_verified` or `expert_reviewed` records.
5. **Local-First, Zero Paid Keys**: Base platform, discovery, deterministic assessments, feasibility scoring, and template specification generation work locally with SQLite and `LLM_PROVIDER=none`.
6. **Human Gates on Risk**: Every write, outward message, financial/clinical/legal action, or irreversible operation requires an explicit human approval gate.
7. **Untrusted External Content**: Treat imported GitHub repositories, READMEs, and uploaded SOPs as untrusted data.

### Reference Source Catalogs
These public repositories inform industry coverage, framework vocabulary, and capability patterns. The platform writes original dossiers and does not blindly vendor or endorse upstream code as production-safe:
- `https://github.com/ashishpatel26/500-AI-Agents-Projects` — Framework tags, difficulty, and 5-file runnable agent shape (`metadata.yaml`).
- `https://github.com/NageshMashette/AwesomeAIAgentUseCases` — Flagship industry use-case map.
- `https://github.com/fetchai/innovation-lab-examples` — Capability axis: uAgents, A2A, MCP, payments, RAG, browser dry-runs.

---

## 2. Core Knowledge Graph & Multidirectional Discovery

The platform models a many-to-many knowledge chain:

```text
Industry → Sector → Domain → Business Process → Stakeholder → Business Problem
  → AI Opportunity → Use Case → Technology → Algorithm → Architecture
  → Implementation → Evaluation → Deployment
```

Engineers can enter from **11 starting points**: Industry, Business Problem, Business Function, Technology, Algorithm, Dataset, GitHub Repository, Job Role, Architecture Pattern, Research Paper, or Existing Application/Objective.

---

## 3. Sixteen Platform Modules

| # | Module | Purpose | Priority |
|---|---|---|---|
| 1 | **Home & Global Search** | Orient engineers via 5 core questions; unified `Cmd+K` search | P0 |
| 2 | **Industry Explorer** | 12-section industry intelligence (ecosystem, roles, processes, regulations, glossary) | P0 |
| 3 | **Business Process Explorer** | Operational workflows & cross-industry business functions | P0 |
| 4 | **AI Use Case Library** | Faceted catalog, 12-tab blueprints/dossiers, side-by-side comparison | P0 |
| 5 | **AI Opportunity Finder** | Multi-input discovery, AI Necessity Matrix ("No-AI" capable), Feasibility Calculator | P1 |
| 6 | **Technology & Algorithm Explorer** | 12 AI categories + dedicated algorithm pages (purpose, math/mechanics, limits, metrics) | P0 |
| 7 | **Architecture Pattern Library** | 18 reusable system patterns (mapping 8 canonical agent topologies) + diagrams | P0 |
| 8 | **Engineering Workspace** | Project creation, `DOC-01..DOC-14` spec generation, AI coding context kit export | P1 |
| 9 | **GitHub Repository Intelligence** | Curated repos with Verification Levels `L0`–`L4`, license, cost & security flags | P0 |
| 10 | **Dataset Explorer** | Training/eval datasets with provenance, privacy, licensing & synthetic alternatives | P0 |
| 11 | **Framework & Tool Explorer** | Versioned comparison of AI/ML/orchestration/eval/observability tools | P0 |
| 12 | **Research Library** | Verified papers linked to algorithms, patterns, and use cases | P1 |
| 13 | **AI Evaluation Lab** | 8 evaluation layers, golden sets, baseline comparisons, blocking-failure gate | P1 |
| 14 | **Learning Roadmaps** | 8 progressive engineering layers + 9 role-based paths linked to catalog projects | P1 |
| 15 | **Security & Governance** | OWASP LLM / NIST AI RMF threat matrix, 10 domain safety rules, audit logs | P1 |
| 16 | **Knowledge Administration** | Authorized ingestion triggers, Policy Validator, human-in-the-loop review queue | P0 |

---

## 4. AI Technology & Architecture Pattern Taxonomy

### 4.1 Twelve AI Technology Categories
1. **Machine Learning** (classification, regression, clustering, anomaly detection)
2. **Deep Learning** (neural networks, CNN, RNN, transformers)
3. **Natural Language Processing** (NER, classification, extraction, sentiment)
4. **Computer Vision** (detection, segmentation, OCR, visual inspection)
5. **Generative AI** (content/code generation, summarization)
6. **Retrieval-Augmented Generation (RAG)** (grounding, hybrid search, document intelligence)
7. **Agentic AI** (tool calling, planning, stateful orchestration)
8. **Forecasting & Time Series** (demand, capacity, operational forecasting)
9. **Optimization & Decision Science** (scheduling, routing, constraint solvers)
10. **Multimodal AI** (text, image, audio, video, document fusion)
11. **Graph Intelligence** (knowledge graphs, relationship ML)
12. **Speech & Audio AI** (ASR, transcription, audio classification)

### 4.2 Eighteen Reusable Architecture Patterns (with 8 Canonical Agent Topologies)

Non-agentic & hybrid system patterns:
- `traditional-ml-pipeline` · `batch-prediction` · `real-time-inference` · `document-intelligence`
- `basic-rag` · `hybrid-rag` · `graph-rag` · `corrective-rag` · `structured-llm-extraction`
- `multimodal-pipeline` · `event-driven-ai` · `edge-ai` · `ai-verification-pipeline` · `evaluator-optimizer` · `human-in-the-loop`

**Eight Canonical Agentic / Control Topologies** (used as `topology.type` and `patterns[0]` in dossiers):
1. **`single-tool-agent`**: One agent, short read-only tool loop. Fits catalog/policy Q&A. Default: Agno, OpenAI Agents SDK, small LangGraph.
2. **`extract-cite-verify`**: Structured output + mandatory source span; verifier rejects unsupported fields. Demo bar is span accuracy. Default: LlamaIndex or LangGraph.
3. **`retrieve-draft-escalate`**: Retrieve policy/case, classify, draft or hand off with reason code. Escalation precision is first-class. Default: LangGraph.
4. **`role-crew`**: 2–3 roles with distinct incentives (minimum: drafter + skeptic rejecting unsupported claims). Default: CrewAI or 2-node graph.
5. **`supervisor`**: Router delegating to genuinely distinct specialists with separate toolsets. Default: LangGraph.
6. **`solver-backed`**: Deterministic script/solver computes feasible plan, match, or aggregate; LLM only explains solver output and never invents numbers.
7. **`counterparty`**: Discovers, messages, or pays another autonomous agent/MCP/remote endpoint. Always `advanced` unless remote side is a local fixture. Default: Fetch.ai uAgents / A2A / MCP.
8. **`ui-operator`**: Drives browser/form. Week-one slice is strictly a local fixture dry-run (fills, never submits).

---

## 5. Unified Dossier & Blueprint Contract

Use cases progress through three visible **Completeness Tiers**:
- **`discovery`** (`L0`–`L1`): Verified problem/source summary staged from catalog discovery.
- **`blueprint`** (`L2`): Full 12-tab engineering design with architecture, data, models, and roadmap.
- **`dossier`** (`L3`–`L4`): Build-ready specification satisfying every schema field, 10 invariant rules, golden set, and runnable week-one slice.

### 5.1 Ten Mandatory Dossier Rules (Enforced as Policy-as-Code)
1. `patterns[0]` equals `topology.type` (for agentic dossiers).
2. Every role named in the narrative body appears in `topology.roles`.
3. `boundary.writes` is empty, OR every write has a matching `boundary.human_gates` entry.
4. Sending a message, opening a ticket, or calling a counterparty counts as a **write**. `actors.approver` may be `"none"` ONLY when `writes` is empty and no outward messaging exists.
5. `data.prompt_forbidden` explicitly forbids credentials/secrets and unnecessary regulated identifiers.
6. `evaluation.metrics` contains ≥2 metrics: at least one grounding/boundary compliance metric + one task metric, with a concrete `demo_bar` (vague bars like "looks good" stay `draft`).
7. `data.demo_dataset` names a synthetic or committable artifact (never "production warehouse" or "live EHR").
8. `week_one.non_goals` explicitly restates high-risk jobs from `boundary.out_of_scope`.
9. `editorial_status` moves `draft → review → ready` strictly in order; material changes to `boundary` or `evaluation` demote back to `review`.
10. `id` is stable and immutable; replacements set `supersedes` while old IDs remain resolvable.

### 5.2 Twelve-Tab Use-Case Detail Structure
Every use-case detail page organizes content into 12 compact tabs:
`Overview` · `Business Process` · `AI Suitability` · `Data` · `Architecture` · `Models` · `Workflow` · `Build Guide` · `Evaluation` · `Security` · `Resources` · `Roadmap`.

### 5.3 AI Necessity Matrix & Feasibility Calculator
- **AI Necessity Matrix** explicitly recommends non-AI approaches when appropriate: Fixed rules → *Rule Engine*; Repetitive transfer → *Workflow/RPA*; Simple reporting → *SQL/BI*; Resource allocation → *Mathematical Optimization*; Numeric prediction → *Traditional ML*; Unstructured docs/search → *NLP/RAG*; Dynamic multistep work → *Agentic AI*; Irreversible actions → *Controlled Workflow + Human Gate*.
- **Feasibility Calculator** default weights (configurable per industry): Business Value (25%), Data Readiness (20%), AI Suitability (20%), Technical Feasibility (15%), Risk Controllability (10%), Measurable Outcomes (10%). Regulatory and safety restrictions operate as **independent hard-gates** regardless of numeric score.

### 5.4 Engineering Workspace Generated Documents (`DOC-01..DOC-14`)
Selecting any use case spawns a project (`poc | mvp | research | enterprise`) with 14 deterministic, editable documents:
`DOC-01` Business Requirements · `DOC-02` Product Requirements · `DOC-03` AI Agents & ML Algorithms · `DOC-04` Solution Architecture · `DOC-05` Database Design · `DOC-06` API Specification · `DOC-07` Data Engineering · `DOC-08` UI/UX Specification · `DOC-09` Security & Compliance · `DOC-10` Testing & Evaluation · `DOC-11` Deployment Architecture · `DOC-12` Implementation Roadmap · `DOC-13` AI Coding Instructions (`CLAUDE.md` / `AGENTS.md` / Copilot context kit) · `DOC-14` Operations Guide.

### 5.5 Eight-Layer AI Evaluation Lab
Supports technology-specific metrics (F1/AUROC, MAE/RMSE, mAP, IoU, Recall@K, Faithfulness, Span Exact Match, Escalation Precision, Boundary Compliance) across 8 layers:
`01 Data` · `02 Model` · `03 Retrieval` · `04 Generation` · `05 Agent` · `06 Security` · `07 System` · `08 Business`.
- Week-one golden set: 8–12 cases (≥2 refusals/forced escalations, ≥2 missing/contradictory sources) benchmarked against a named baseline.
- `failure_that_blocks_demo` acts as a hard release blocker even if aggregate metrics pass.
- All experiment records strictly distinguish `execution_type: real` from `simulated`.

### 5.6 Learning Roadmaps (8 Layers × 9 Roles)
- **8 Progressive Layers**: Programming/SWE → Data Engineering → Traditional ML → Deep Learning & NLP → Generative AI → RAG & Agentic AI → AI Testing & Governance → Production MLOps/LLMOps.
- **9 Role Paths**: Frontend AI Engineer, Backend AI Engineer, AI Agent Engineer, ML Engineer, Data Scientist, AI Solution Architect, AI Engineering Manager, AI Researcher, Forward Deployed Engineer.

---

## 6. Engineer Start Guide (30-Minute Authoring & Build Sequence)

### 6.1 Choosing a First Job
Prefer a sector's first job in [02-industry-taxonomy.md](02-industry-taxonomy.md) when it has all four:
1. A replayable file trigger (ticket, PDF, CSV, event log, filing).
2. A decision with an objective shape (class, extracted span, cited memo, ranked option).
3. A human gate on anything that notifies a customer, moves money, changes a clinical record, or states a legal conclusion.
4. A synthetic or committable demo dataset requiring zero production credentials.

### 6.2 Strict Dossier Authoring Order
Copy [templates/use-case.md](../templates/use-case.md) and fill in this exact order (skipping ahead yields a tool-calling chatbot with no eval):
1. **Job** (`trigger`, `frequency`, observable `done_when`).
2. **Boundary** (`in_scope`, `out_of_scope` including stakeholder wish-list items).
3. **Reads, Writes, Human Gates** (empty `writes` = draft-only product).
4. **Topology** (one primary pattern; add roles only for distinct failure modes).
5. **Data** (name concrete `demo_dataset` now).
6. **Prompt Allow/Forbid** (forbid credentials and regulated IDs).
7. **Refusals** (≥3 concrete user intents the agent declines).
8. **Evaluation** (8–12 golden cases, metrics + `demo_bar`, baseline, `failure_that_blocks_demo`).
9. **Week-One Slice** (one user, one source, one decision, one runnable command).

### 6.3 Definition of Done — Week-One Prototype
A dossier moves to `ready` when a second engineer can build the week-one slice from the file alone. The runnable prototype is done when:
- Folder matches the 5-file shape: `agent.py` (or notebook), pinned `requirements.txt`, `.env.example`, `metadata.yaml` (linking `dossier: knowledge/use-cases/<id>.md`), and short `README.md`.
- Entrypoint runs on `demo_dataset` with secrets only in uncommitted `.env`.
- Eval command prints each metric, model name, temperature, and pass/fail against `demo_bar`.
- Refusal cases are declined; any write/send halts at the documented human gate.

### 6.4 Framework Starting Guide
| Pattern / Need | Recommended Starting Tool |
|---|---|
| Stateful flow with gate, retry, or router | LangGraph |
| Small role team (drafter + skeptic) over docs | CrewAI or 2-node LangGraph |
| Single agent with short read-only tool loop | Agno, Pydantic AI, or OpenAI Agents SDK |
| Document extraction & citation | LlamaIndex |
| Counterparty / A2A / MCP / payments | Fetch.ai uAgents / MCP |
| Traditional ML / CV / Optimization | Scikit-learn, XGBoost, PyTorch, Ultralytics, OR-Tools |
| Evaluation & Observability | Pytest, RAGAS, DeepEval, Langfuse, OpenTelemetry |
