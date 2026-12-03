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

async function fetchJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => fetchJson<HealthResponse>("/api/v1/health"),
  industries: (search?: string) => {
    const qs = search ? `?search=${encodeURIComponent(search)}&limit=100` : "?limit=100";
    return fetchJson<PaginatedResponse<IndustrySummary>>(`/api/v1/industries${qs}`);
  },
  industry: (slug: string) => fetchJson<IndustryDetail>(`/api/v1/industries/${encodeURIComponent(slug)}`),
  businessFunctions: () => fetchJson<PaginatedResponse<BusinessFunctionOut>>("/api/v1/business-functions"),
  useCases: (params: Record<string, string | undefined>) => {
    const sp = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) sp.set(k, v);
    });
    const qs = sp.toString();
    return fetchJson<PaginatedResponse<UseCaseSummary>>(`/api/v1/use-cases${qs ? `?${qs}` : ""}`);
  },
  useCase: (id: string) => fetchJson<UseCaseDetail>(`/api/v1/use-cases/${encodeURIComponent(id)}`),
  compareUseCases: (ids: string[]) =>
    fetchJson<UseCaseDetail[]>(`/api/v1/use-cases/compare?ids=${encodeURIComponent(ids.join(","))}`),
  search: (q: string) => fetchJson<SearchResponse>(`/api/v1/search?q=${encodeURIComponent(q)}&limit=20`),
};
