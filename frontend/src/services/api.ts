export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}

export interface HealthResponse {
  status: string;
  database_dialect: string;
  auth_mode: string;
  llm_provider: string;
  compile_hash: string | null;
  industries_count: number;
  sectors_count: number;
  use_cases_count: number;
}

export interface SectorOut {
  id: string;
  industry_id: string;
  name: string;
  buyer: string;
  system_of_record: string;
  sensitivity: string;
  first_job: string;
  default_pattern: string;
  week_one_boundary: string;
}

export interface IndustrySummary {
  id: string;
  name: string;
  summary: string;
  buyer: string;
  default_sensitivity: string;
  liability_statement: string;
  regulations: string[];
  sector_count: number;
  use_case_count: number;
}

export interface IndustryDetail extends IndustrySummary {
  sectors: SectorOut[];
  use_cases: UseCaseSummary[];
}

export interface BusinessFunctionOut {
  id: string;
  name: string;
  description: string;
  ai_opportunities: string[];
  use_case_count: number;
}

export interface UseCaseSummary {
  id: string;
  title: string;
  summary: string;
  version: string;
  industry: string;
  sector: string;
  primary_pattern: string;
  status: string;
  completeness_tier: string;
  verification_level: string;
  provenance_status: string;
  difficulty: string;
  sensitivity: string;
  business_functions: string[];
  technologies: string[];
  frameworks: { recommended: string; also: string[] };
  updated_at: string;
}

export interface UseCaseDetail extends UseCaseSummary {
  secondary_industries: string[];
  algorithms: string[];
  patterns: string[];
  actors: { primary: string; approver: string };
  job: { trigger: string; frequency: string; current_workaround: string; done_when: string };
  ai_assessment: { necessity: string; alternatives: string[]; risk_level: string };
  boundary: {
    in_scope: string[];
    out_of_scope: string[];
    reads: string[];
    writes: string[];
    human_gates: string[];
  };
  topology: {
    type: string;
    roles: { name: string; responsibility: string }[];
    handoff: string;
  };
  data: {
    systems_of_record: string[];
    demo_dataset: string;
    prompt_allowed: string[];
    prompt_forbidden: string[];
  };
  state: { session: string[]; case: string[]; never_store: string[] };
  controls: { refusals: string[]; audit: string[]; regulations: string[] };
  evaluation: {
    golden_set: string;
    metrics: { name: string; definition: string; demo_bar: string }[];
    baseline: string;
    failure_that_blocks_demo: string;
  };
  stack: { week_one: string; production_direction: string; counterparty: string };
  references: { title: string; url: string; use: string }[];
  week_one: {
    user: string;
    source: string;
    decision: string;
    deliverable: string;
    non_goals: string[];
  };
  related: string[];
  supersedes: string | null;
  markdown_body: string;
  sector_context: SectorOut | null;
  versions: { version_label: string; content_hash: string; created_at: string }[];
}

export interface SearchResponse {
  query: string;
  total: number;
  results: {
    entity_type: string;
    entity_id: string;
    title: string;
    summary: string;
    snippet: string;
    rank: number;
  }[];
}

export interface TechnologyOut {
  id: string;
  name: string;
  category_order: number;
  summary: string;
  capabilities: string[];
  algorithms: {
    id: string;
    name: string;
    problem_category: string;
    purpose: string;
    prerequisites: string[];
    working_principle: string;
    limitations: string[];
    metrics: string[];
  }[];
}

export interface ArchitecturePatternOut {
  id: string;
  name: string;
  category: string;
  agent_topology_slug: string | null;
  summary: string;
  components: string[];
  advantages: string[];
  disadvantages: string[];
  failure_modes: string[];
  cost_profile: string;
}

export interface RepositoryOut {
  id: string;
  name: string;
  owner: string;
  url: string;
  description: string;
  languages: string[];
  frameworks: string[];
  license: string;
  verification_level: string;
  provenance_status: string;
  requires_paid_api: boolean;
  security_notes: string;
}

export interface DatasetOut {
  id: string;
  name: string;
  source_platform: string;
  url: string;
  format: string;
  size_label: string;
  license: string;
  access_restrictions: string;
  privacy_notes: string;
  synthetic_alternative: string;
  industries: string[];
  verification_level: string;
}

export interface ReviewItemOut {
  id: string;
  entity_type: string;
  candidate_id: string;
  canonical_url: string | null;
  provenance_status: string;
  review_status: string;
  reviewer: string | null;
  review_notes: string | null;
  created_at: string;
}

export interface ProjectDoc {
  doc_code: string;
  title: string;
  content_markdown: string;
  provenance_status: string;
  version: number;
}

export interface ProjectTask {
  id: string;
  phase: string;
  title: string;
  acceptance_criteria: string;
  status: string;
}

export interface ProjectDetail {
  id: string;
  name: string;
  use_case_id: string | null;
  scope: string;
  status: string;
  documents: ProjectDoc[];
  tasks: ProjectTask[];
}

export interface EvalLayerOut {
  id: string;
  order: number;
  name: string;
  focus: string;
}

export interface ExperimentOut {
  id: string;
  use_case_id?: string | null;
  name: string;
  model_name: string;
  temperature: number | null;
  baseline_name: string;
  execution_type: string;
  blocking_failure_occurred: boolean;
  deployment_decision: string;
  metrics: { layer: string; metric_name: string; measured_value: number; target_bar: string; passed: boolean }[];
}

export interface LearningPathsOut {
  layers: { layer: number; title: string; topics: string[] }[];
  roles: { role: string; focus: string; recommended_use_cases: string[] }[];
}

export interface AssessResult {
  is_ai_recommended: boolean;
  recommended_approach: string;
  rationale: string;
  suggested_patterns: string[];
  matched_use_cases: { id: string; title: string; summary: string }[];
}

export interface FeasibilityResult {
  id: string;
  weighted_score: number;
  verdict: string;
  is_ai_recommended: boolean;
  regulatory_gates: string[];
}

interface AtlasSnapshot {
  health: HealthResponse;
  industries: PaginatedResponse<IndustrySummary>;
  industries_by_slug: Record<string, IndustryDetail>;
  business_functions: PaginatedResponse<BusinessFunctionOut>;
  use_cases: PaginatedResponse<UseCaseSummary>;
  use_cases_by_id: Record<string, UseCaseDetail>;
  technologies: TechnologyOut[];
  architectures: ArchitecturePatternOut[];
  repositories: RepositoryOut[];
  datasets: DatasetOut[];
  projects: ProjectDetail[];
  eval_layers: EvalLayerOut[];
  eval_experiments: ExperimentOut[];
  learning_paths: LearningPathsOut;
  reviews: ReviewItemOut[];
}

const isLocalHost =
  typeof window !== "undefined" &&
  (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1");

let snapshotPromise: Promise<AtlasSnapshot> | null = null;
let backendAvailable: boolean | null = isLocalHost ? null : false;

async function getSnapshot(): Promise<AtlasSnapshot> {
  if (!snapshotPromise) {
    const base = import.meta.env.BASE_URL || "/";
    snapshotPromise = fetch(`${base}data/atlas-snapshot.json`).then((r) => {
      if (!r.ok) throw new Error("Failed to load static snapshot");
      return r.json() as Promise<AtlasSnapshot>;
    });
  }
  return snapshotPromise;
}

async function tryBackend<T>(url: string, init?: RequestInit): Promise<T | null> {
  if (backendAvailable === false) return null;
  try {
    const res = await fetch(url, init);
    if (!res.ok) return null;
    backendAvailable = true;
    return (await res.json()) as T;
  } catch {
    backendAvailable = false;
    return null;
  }
}

const LS_PROJECTS = "ias_static_projects_v1";
const LS_EXPERIMENTS = "ias_static_experiments_v1";
const LS_REVIEWS = "ias_static_reviews_v1";

function loadLocal<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function saveLocal<T>(key: string, value: T): void {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // ignore quota errors
  }
}

const NECESSITY_CLIENT: Record<string, { is_ai: boolean; approach: string; rationale: string; patterns: string[] }> = {
  fixed_rules: { is_ai: false, approach: "Deterministic Rule Engine (No AI)", rationale: "Explicit stable business rules are faster, cheaper, and 100% auditable in code.", patterns: [] },
  repetitive_transfer: { is_ai: false, approach: "Workflow Automation / ETL / RPA (No AI)", rationale: "Structured system-to-system data movement does not benefit from LLMs.", patterns: [] },
  simple_reporting: { is_ai: false, approach: "SQL & Business Intelligence Dashboard (No AI)", rationale: "Structured aggregations should be computed deterministically in SQL.", patterns: [] },
  numeric_prediction: { is_ai: true, approach: "Traditional Machine Learning / Forecasting", rationale: "Tabular ML and time-series models outperform LLMs on numeric accuracy and cost.", patterns: ["traditional-ml-pipeline"] },
  unstructured_docs: { is_ai: true, approach: "Structured LLM Extraction with Span Verification", rationale: "Varied document layouts benefit from schema-constrained extraction + verbatim span checks.", patterns: ["extract-cite-verify"] },
  knowledge_search: { is_ai: true, approach: "Hybrid Search + Cited RAG", rationale: "Lexical + semantic retrieval grounds answers in verified organizational policies.", patterns: ["hybrid-rag", "retrieve-draft-escalate"] },
  resource_allocation: { is_ai: true, approach: "Mathematical Optimization + Solver-Backed Explainer", rationale: "Constraint solvers guarantee feasibility; LLM only narrates solver output.", patterns: ["solver-backed"] },
  draft_generation: { is_ai: true, approach: "Grounded Generative Drafting with Human Review", rationale: "Accelerates first drafts when grounded in policy spans and held behind human send gates.", patterns: ["retrieve-draft-escalate", "role-crew"] },
  multistep_decisions: { is_ai: true, approach: "Bounded Agentic Workflow (LangGraph)", rationale: "Dynamic routing and isolated tools require stateful orchestration with refusal checks.", patterns: ["retrieve-draft-escalate", "supervisor"] },
  irreversible_actions: { is_ai: true, approach: "Controlled Workflow with Mandatory Human Approval Gate", rationale: "Any action moving money or changing clinical/legal records must pause for human sign-off.", patterns: ["human-in-the-loop"] },
};

export const api = {
  health: async (): Promise<HealthResponse> => {
    const live = await tryBackend<HealthResponse>("/api/v1/health");
    if (live) return live;
    const snap = await getSnapshot();
    return { ...snap.health, database_dialect: "static-snapshot" };
  },

  industries: async (search?: string): Promise<PaginatedResponse<IndustrySummary>> => {
    const qs = search ? `?search=${encodeURIComponent(search)}&limit=100` : "?limit=100";
    const live = await tryBackend<PaginatedResponse<IndustrySummary>>(`/api/v1/industries${qs}`);
    if (live) return live;
    const snap = await getSnapshot();
    const q = search?.trim().toLowerCase() ?? "";
    const items = q
      ? snap.industries.items.filter(
          (i) => i.name.toLowerCase().includes(q) || i.summary.toLowerCase().includes(q)
        )
      : snap.industries.items;
    return { items, total: items.length, limit: 100, offset: 0 };
  },

  industry: async (slug: string): Promise<IndustryDetail> => {
    const live = await tryBackend<IndustryDetail>(`/api/v1/industries/${encodeURIComponent(slug)}`);
    if (live) return live;
    const snap = await getSnapshot();
    const found = snap.industries_by_slug[slug];
    if (!found) throw new Error("Industry not found");
    return found;
  },

  businessFunctions: async (): Promise<PaginatedResponse<BusinessFunctionOut>> => {
    const live = await tryBackend<PaginatedResponse<BusinessFunctionOut>>("/api/v1/business-functions");
    if (live) return live;
    return (await getSnapshot()).business_functions;
  },

  useCases: async (params: Record<string, string | undefined>): Promise<PaginatedResponse<UseCaseSummary>> => {
    const sp = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) sp.set(k, v);
    });
    const qs = sp.toString();
    const live = await tryBackend<PaginatedResponse<UseCaseSummary>>(`/api/v1/use-cases${qs ? `?${qs}` : ""}`);
    if (live) return live;
    const snap = await getSnapshot();
    let items = snap.use_cases.items;
    if (params.industry) items = items.filter((u) => u.industry === params.industry);
    if (params.sensitivity) items = items.filter((u) => u.sensitivity === params.sensitivity);
    if (params.difficulty) items = items.filter((u) => u.difficulty === params.difficulty);
    if (params.pattern) items = items.filter((u) => u.primary_pattern === params.pattern);
    if (params.function) items = items.filter((u) => u.business_functions.includes(params.function!));
    return { items, total: items.length, limit: 100, offset: 0 };
  },

  useCase: async (id: string): Promise<UseCaseDetail> => {
    const live = await tryBackend<UseCaseDetail>(`/api/v1/use-cases/${encodeURIComponent(id)}`);
    if (live) return live;
    const snap = await getSnapshot();
    const found = snap.use_cases_by_id[id];
    if (!found) throw new Error("Use case not found");
    return found;
  },

  compareUseCases: async (ids: string[]): Promise<UseCaseDetail[]> => {
    const live = await tryBackend<UseCaseDetail[]>(
      `/api/v1/use-cases/compare?ids=${encodeURIComponent(ids.join(","))}`
    );
    if (live) return live;
    const snap = await getSnapshot();
    return ids.map((id) => snap.use_cases_by_id[id]).filter(Boolean);
  },

  search: async (q: string): Promise<SearchResponse> => {
    const live = await tryBackend<SearchResponse>(`/api/v1/search?q=${encodeURIComponent(q)}&limit=20`);
    if (live) return live;
    const snap = await getSnapshot();
    const terms = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const hits: SearchResponse["results"] = [];
    const match = (blob: string) => terms.some((t) => blob.toLowerCase().includes(t));

    for (const uc of snap.use_cases.items) {
      if (match(`${uc.title} ${uc.summary} ${uc.industry} ${uc.sector} ${uc.primary_pattern}`)) {
        hits.push({ entity_type: "use_case", entity_id: uc.id, title: uc.title, summary: uc.summary, snippet: uc.summary, rank: 1 });
      }
    }
    for (const ind of snap.industries.items) {
      if (match(`${ind.name} ${ind.summary} ${ind.id}`)) {
        hits.push({ entity_type: "industry", entity_id: ind.id, title: ind.name, summary: ind.summary, snippet: ind.summary, rank: 2 });
      }
    }
    for (const p of snap.architectures) {
      if (match(`${p.name} ${p.summary} ${p.category}`)) {
        hits.push({ entity_type: "pattern", entity_id: p.id, title: p.name, summary: p.summary, snippet: p.summary, rank: 3 });
      }
    }
    return { query: q, total: hits.length, results: hits.slice(0, 20) };
  },

  technologies: async (): Promise<TechnologyOut[]> =>
    (await tryBackend<TechnologyOut[]>("/api/v1/technologies")) ?? (await getSnapshot()).technologies,

  architectures: async (): Promise<ArchitecturePatternOut[]> =>
    (await tryBackend<ArchitecturePatternOut[]>("/api/v1/architectures")) ?? (await getSnapshot()).architectures,

  repositories: async (): Promise<RepositoryOut[]> =>
    (await tryBackend<RepositoryOut[]>("/api/v1/repositories")) ?? (await getSnapshot()).repositories,

  datasets: async (): Promise<DatasetOut[]> =>
    (await tryBackend<DatasetOut[]>("/api/v1/datasets")) ?? (await getSnapshot()).datasets,

  reviews: async (): Promise<ReviewItemOut[]> => {
    const live = await tryBackend<ReviewItemOut[]>("/api/v1/admin/reviews");
    if (live) return live;
    const snap = await getSnapshot();
    return loadLocal<ReviewItemOut[]>(LS_REVIEWS, snap.reviews);
  },

  decideReview: async (id: string, decision: "approved" | "rejected" | "revision_requested", notes: string) => {
    const live = await tryBackend(`/api/v1/admin/reviews/${encodeURIComponent(id)}/decision`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ decision, notes }),
    });
    if (live) return live;
    const snap = await getSnapshot();
    const list = loadLocal<ReviewItemOut[]>(LS_REVIEWS, snap.reviews).map((r) =>
      r.id === id
        ? {
            ...r,
            review_status: decision,
            provenance_status: decision === "approved" ? "expert_reviewed" : r.provenance_status,
            review_notes: notes,
          }
        : r
    );
    saveLocal(LS_REVIEWS, list);
    return { id, review_status: decision };
  },

  assess: async (payload: { industry: string; situation_type: string; problem_statement: string }): Promise<AssessResult> => {
    const live = await tryBackend<AssessResult>("/api/v1/ai/assess", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (live) return live;
    const rule = NECESSITY_CLIENT[payload.situation_type] ?? NECESSITY_CLIENT.knowledge_search;
    const searchRes = await api.search(`${payload.industry} ${payload.problem_statement}`);
    return {
      is_ai_recommended: rule.is_ai,
      recommended_approach: rule.approach,
      rationale: rule.rationale,
      suggested_patterns: rule.patterns,
      matched_use_cases: searchRes.results
        .filter((h) => h.entity_type === "use_case")
        .slice(0, 4)
        .map((h) => ({ id: h.entity_id, title: h.title, summary: h.summary })),
    };
  },

  feasibility: async (payload: {
    industry: string;
    problem_statement: string;
    sensitivity: string;
    irreversible_actions: boolean;
    business_value: number;
    data_readiness: number;
    ai_suitability: number;
    technical_feasibility: number;
    risk_controllability: number;
    measurable_outcomes: number;
  }): Promise<FeasibilityResult> => {
    const live = await tryBackend<FeasibilityResult>("/api/v1/ai/feasibility", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (live) return live;
    const score =
      Math.round(
        (payload.business_value * 0.25 +
          payload.data_readiness * 0.2 +
          payload.ai_suitability * 0.2 +
          payload.technical_feasibility * 0.15 +
          payload.risk_controllability * 0.1 +
          payload.measurable_outcomes * 0.1) *
          10
      ) / 10;
    const gates: string[] = [];
    if (
      payload.sensitivity === "regulated" ||
      ["healthcare", "legal", "human-resources", "insurance", "pharmaceuticals", "government"].includes(payload.industry)
    ) {
      gates.push("REGULATED-DATA-GATE: Synthetic-only demo data and documented regulatory controls mandatory.");
    }
    if (payload.irreversible_actions) {
      gates.push("HUMAN-APPROVAL-GATE: Explicit human sign-off required before every external write or notification.");
    }
    if (payload.ai_suitability < 40) {
      gates.push("NO-AI-ADVISORY: Low AI suitability score; evaluate deterministic rules, SQL, or workflow automation first.");
    }
    const verdict =
      payload.ai_suitability < 40
        ? "Use Conventional Software (No AI)"
        : score >= 75 && gates.length === 0
          ? "Strong Candidate"
          : score >= 60
            ? "Conditional Candidate (Satisfy Gates & Weak Dimensions)"
            : "Defer — Resolve Data/Feasibility Gaps First";
    return {
      id: `local-${Date.now()}`,
      weighted_score: score,
      verdict,
      is_ai_recommended: payload.ai_suitability >= 40,
      regulatory_gates: gates,
    };
  },

  projects: async (): Promise<ProjectDetail[]> => {
    const live = await tryBackend<ProjectDetail[]>("/api/v1/projects");
    if (live) return live;
    const snap = await getSnapshot();
    return loadLocal<ProjectDetail[]>(LS_PROJECTS, snap.projects);
  },

  project: async (id: string): Promise<ProjectDetail> => {
    const live = await tryBackend<ProjectDetail>(`/api/v1/projects/${encodeURIComponent(id)}`);
    if (live) return live;
    const list = await api.projects();
    const found = list.find((p) => p.id === id);
    if (!found) throw new Error("Project not found");
    return found;
  },

  createProject: async (payload: { name: string; use_case_id: string | null; scope: string }): Promise<ProjectDetail> => {
    const live = await tryBackend<ProjectDetail>("/api/v1/projects", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (live) return live;
    const snap = await getSnapshot();
    const uc = payload.use_case_id ? snap.use_cases_by_id[payload.use_case_id] : null;
    const baseDocs = snap.projects[0]?.documents ?? [];
    const created: ProjectDetail = {
      id: `proj-${Date.now()}`,
      name: payload.name,
      use_case_id: payload.use_case_id,
      scope: payload.scope,
      status: "planning",
      documents: baseDocs.map((d) => ({
        ...d,
        content_markdown: `# ${d.doc_code}: ${d.title} — ${payload.name}\n\n- **Use Case:** ${uc ? uc.title : payload.name}\n- **Scope:** ${payload.scope}\n- **Pattern:** ${uc ? uc.primary_pattern : "retrieve-draft-escalate"}\n- **Done When:** ${uc ? uc.job.done_when : "Measurable workflow outcome"}\n- **Demo Dataset:** ${uc ? uc.data.demo_dataset : "Synthetic local fixture"}\n- **Blocking Failure:** ${uc ? uc.evaluation.failure_that_blocks_demo : "Any boundary violation"}\n`,
        provenance_status: "template",
        version: 1,
      })),
      tasks: snap.projects[0]?.tasks ?? [],
    };
    const next = [created, ...loadLocal<ProjectDetail[]>(LS_PROJECTS, snap.projects)];
    saveLocal(LS_PROJECTS, next);
    return created;
  },

  updateProjectDoc: async (projectId: string, docCode: string, content: string) => {
    const live = await tryBackend(`/api/v1/projects/${encodeURIComponent(projectId)}/documents/${encodeURIComponent(docCode)}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content_markdown: content }),
    });
    if (live) return live;
    const snap = await getSnapshot();
    const list = loadLocal<ProjectDetail[]>(LS_PROJECTS, snap.projects).map((p) =>
      p.id === projectId
        ? {
            ...p,
            documents: p.documents.map((d) =>
              d.doc_code === docCode
                ? { ...d, content_markdown: content, provenance_status: "human_edited", version: d.version + 1 }
                : d
            ),
          }
        : p
    );
    saveLocal(LS_PROJECTS, list);
    return { doc_code: docCode, provenance_status: "human_edited" };
  },

  evalLayers: async (): Promise<EvalLayerOut[]> =>
    (await tryBackend<EvalLayerOut[]>("/api/v1/evaluations/layers")) ?? (await getSnapshot()).eval_layers,

  evalExperiments: async (): Promise<ExperimentOut[]> => {
    const live = await tryBackend<ExperimentOut[]>("/api/v1/evaluations/experiments");
    if (live) return live;
    const snap = await getSnapshot();
    return loadLocal<ExperimentOut[]>(LS_EXPERIMENTS, snap.eval_experiments);
  },

  createExperiment: async (payload: {
    use_case_id: string | null;
    name: string;
    model_name: string;
    temperature: number;
    baseline_name: string;
    execution_type: "real" | "simulated";
    blocking_failure_occurred: boolean;
    metrics: ExperimentOut["metrics"];
  }): Promise<ExperimentOut> => {
    const live = await tryBackend<ExperimentOut>("/api/v1/evaluations/experiments", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (live) return live;
    const snap = await getSnapshot();
    const allPassed = payload.metrics.every((m) => m.passed);
    const decision =
      payload.blocking_failure_occurred || !allPassed
        ? "blocked"
        : payload.execution_type === "simulated"
          ? "pending"
          : "approved";
    const created: ExperimentOut = { id: `exp-${Date.now()}`, ...payload, deployment_decision: decision };
    const next = [created, ...loadLocal<ExperimentOut[]>(LS_EXPERIMENTS, snap.eval_experiments)];
    saveLocal(LS_EXPERIMENTS, next);
    return created;
  },

  learningPaths: async (): Promise<LearningPathsOut> =>
    (await tryBackend<LearningPathsOut>("/api/v1/learning-paths")) ?? (await getSnapshot()).learning_paths,
};
