import React from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, Download } from "lucide-react";
import { api } from "../../services/api";
import { Badge, SensitivityBadge, TierBadge } from "../../components/Badges";

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "process", label: "Business Process" },
  { id: "suitability", label: "AI Suitability" },
  { id: "data", label: "Data" },
  { id: "architecture", label: "Architecture" },
  { id: "models", label: "Models" },
  { id: "workflow", label: "Workflow" },
  { id: "build", label: "Build Guide" },
  { id: "evaluation", label: "Evaluation" },
  { id: "security", label: "Security" },
  { id: "resources", label: "Resources" },
  { id: "roadmap", label: "Roadmap" },
] as const;

type TabId = (typeof TABS)[number]["id"];

export const UseCaseDetailPage: React.FC = () => {
  const { id = "" } = useParams();
  const [params, setParams] = useSearchParams();
  const activeTab = (params.get("tab") as TabId) || "overview";

  const { data: uc, isLoading, error } = useQuery({
    queryKey: ["use-case", id],
    queryFn: () => api.useCase(id),
    enabled: Boolean(id),
  });

  if (isLoading) return <div className="text-sm text-slate-500">Loading dossier...</div>;
  if (error || !uc) return <div className="text-sm text-rose-600">Use case not found.</div>;

  const downloadJson = () => {
    const blob = new Blob([JSON.stringify(uc, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${uc.id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-4">
      {/* Breadcrumb */}
      <div className="text-xs text-slate-500">
        <Link to="/industries" className="hover:underline">
          Industries
        </Link>{" "}
        /{" "}
        <Link to={`/industries/${uc.industry}`} className="hover:underline">
          {uc.industry}
        </Link>{" "}
        / <span className="text-slate-800 font-medium">{uc.id}</span>
      </div>

      {/* Header */}
      <section className="rounded-lg border border-slate-200 bg-white p-5 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
          <div>
            <div className="flex flex-wrap gap-1.5 mb-2">
              <TierBadge value={uc.completeness_tier} />
              <SensitivityBadge value={uc.sensitivity} />
              <Badge label={uc.status} className="bg-emerald-50 text-emerald-800 border-emerald-200" />
              <Badge label={uc.verification_level} className="bg-slate-100 text-slate-700 border-slate-200" />
              <Badge label={uc.provenance_status} className="bg-slate-100 text-slate-700 border-slate-200" />
              <Badge label={uc.difficulty} className="bg-slate-100 text-slate-700 border-slate-200" />
            </div>
            <h1 className="text-xl font-semibold text-slate-900">{uc.title}</h1>
            <p className="mt-1 text-sm text-slate-600">{uc.summary}</p>
          </div>
          <button
            type="button"
            onClick={downloadJson}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 shrink-0"
          >
            <Download className="h-3.5 w-3.5" /> Export JSON
          </button>
        </div>

        {/* Blocking Failure Banner */}
        <div className="rounded-md border border-rose-200 bg-rose-50 px-3 py-2 flex items-start gap-2 text-xs text-rose-900">
          <AlertTriangle className="h-4 w-4 text-rose-600 shrink-0 mt-0.5" />
          <div>
            <span className="font-semibold">Failure That Blocks Demo: </span>
            {uc.evaluation.failure_that_blocks_demo}
          </div>
        </div>
      </section>

      {/* 12 Visible Tabs */}
      <div className="border-b border-slate-200 bg-white rounded-t-lg px-2 overflow-x-auto">
        <div className="flex gap-1 min-w-max" role="tablist">
          {TABS.map((t) => (
            <button
              key={t.id}
              type="button"
              role="tab"
              aria-selected={activeTab === t.id}
              onClick={() => setParams({ tab: t.id })}
              className={`px-3 py-2.5 text-xs font-medium border-b-2 transition-colors whitespace-nowrap ${
                activeTab === t.id
                  ? "border-indigo-600 text-indigo-700"
                  : "border-transparent text-slate-600 hover:text-slate-900"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content Panel */}
      <section className="rounded-b-lg border border-t-0 border-slate-200 bg-white p-5 text-sm space-y-4">
        {activeTab === "overview" && (
          <div className="space-y-5">
            {/* What / Why / Problem / Solution / Outcome Grid */}
            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 space-y-1.5">
                <h2 className="text-xs font-semibold uppercase tracking-wide text-indigo-700">
                  1. What It Is
                </h2>
                <p className="text-sm text-slate-800">{uc.summary}</p>
                <div className="text-xs text-slate-600 pt-1">
                  <strong>Primary Pattern:</strong>{" "}
                  <span className="font-mono text-indigo-700">{uc.primary_pattern}</span> ·{" "}
                  <strong>Primary User:</strong> {uc.actors.primary} ·{" "}
                  <strong>Approver:</strong> {uc.actors.approver}
                </div>
              </div>

              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 space-y-1.5">
                <h2 className="text-xs font-semibold uppercase tracking-wide text-indigo-700">
                  2. Why It Matters (AI Justification)
                </h2>
                <p className="text-sm text-slate-800">{uc.ai_assessment.necessity}</p>
                <div className="text-xs text-slate-600 pt-1">
                  <strong>Simpler Alternatives Considered:</strong>{" "}
                  {uc.ai_assessment.alternatives.join("; ")}
                </div>
              </div>

              <div className="rounded-lg border border-amber-200 bg-amber-50/50 p-4 space-y-1.5">
                <h2 className="text-xs font-semibold uppercase tracking-wide text-amber-800">
                  3. The Problem Today
                </h2>
                <p className="text-sm text-slate-800">
                  <strong>Trigger ({uc.job.frequency}):</strong> {uc.job.trigger}
                </p>
                <p className="text-xs text-slate-700">
                  <strong>Current Manual Workaround:</strong> {uc.job.current_workaround}
                </p>
              </div>

              <div className="rounded-lg border border-emerald-200 bg-emerald-50/50 p-4 space-y-1.5">
                <h2 className="text-xs font-semibold uppercase tracking-wide text-emerald-800">
                  4. Proposed Solution & Human Gates
                </h2>
                <p className="text-sm text-slate-800">{uc.topology.handoff}</p>
                <p className="text-xs text-slate-700">
                  <strong>Human Gate:</strong> {uc.boundary.human_gates.join("; ")}
                </p>
              </div>
            </div>

            {/* Expected Outcome */}
            <div className="rounded-lg border border-indigo-200 bg-indigo-50/40 p-4 space-y-2">
              <h2 className="text-xs font-semibold uppercase tracking-wide text-indigo-800">
                5. Expected Outcome & Measurable Bar
              </h2>
              <p className="text-sm font-medium text-slate-900">{uc.job.done_when}</p>
              <div className="grid gap-2 sm:grid-cols-2 pt-1">
                {uc.evaluation.metrics.map((m) => (
                  <div key={m.name} className="rounded border border-indigo-100 bg-white px-3 py-2 text-xs">
                    <div className="font-mono font-semibold text-indigo-700">{m.name}</div>
                    <div className="text-slate-700 mt-0.5">{m.demo_bar}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Basic Inputs Required to Build This App */}
            <div className="rounded-lg border border-slate-300 bg-white p-4 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2">
                <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-900">
                  6. Basic Inputs Required to Build This App (Week-One Blueprint)
                </h2>
                <Link
                  to={`/workspace?useCase=${encodeURIComponent(uc.id)}`}
                  className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-700"
                >
                  Open in Workspace (14 Docs)
                </Link>
              </div>

              <div className="grid gap-4 md:grid-cols-2 text-xs">
                <div className="space-y-2">
                  <div>
                    <strong className="text-slate-800">Required Data Sources (Reads):</strong>
                    <ul className="mt-1 list-disc pl-5 text-slate-700 space-y-0.5">
                      {uc.boundary.reads.map((r) => (
                        <li key={r}>{r}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <strong className="text-slate-800">Demo Dataset to Start Today:</strong>
                    <p className="mt-0.5 text-slate-700">{uc.data.demo_dataset}</p>
                  </div>
                  <div>
                    <strong className="text-slate-800">Minimum Tech Stack:</strong>
                    <p className="mt-0.5 text-slate-700">{uc.stack.week_one}</p>
                  </div>
                </div>

                <div className="space-y-2">
                  <div>
                    <strong className="text-emerald-700">Allowed Prompt Inputs:</strong>
                    <ul className="mt-1 list-disc pl-5 text-slate-700 space-y-0.5">
                      {uc.data.prompt_allowed.map((p) => (
                        <li key={p}>{p}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <strong className="text-rose-700">Forbidden Inputs (Never Pass to Model):</strong>
                    <ul className="mt-1 list-disc pl-5 text-slate-700 space-y-0.5">
                      {uc.data.prompt_forbidden.map((p) => (
                        <li key={p}>{p}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <strong className="text-slate-800">Week-One Deliverable:</strong>
                    <p className="mt-0.5 text-slate-700">{uc.week_one.deliverable}</p>
                  </div>
                </div>
              </div>
            </div>

            {uc.sector_context && (
              <div className="rounded border border-slate-200 bg-slate-50 p-3 text-xs space-y-1">
                <div className="font-semibold text-slate-800">
                  Sector Context: {uc.sector_context.name} ({uc.sector_context.id})
                </div>
                <div>
                  <strong>System of Record:</strong> {uc.sector_context.system_of_record}
                </div>
                <div>
                  <strong>Week-One Boundary:</strong> {uc.sector_context.week_one_boundary}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === "process" && (
          <div className="space-y-3">
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">Trigger</h2>
              <p className="mt-1">{uc.job.trigger}</p>
            </div>
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">Frequency</h2>
              <p className="mt-1">{uc.job.frequency}</p>
            </div>
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">Current Workaround</h2>
              <p className="mt-1">{uc.job.current_workaround}</p>
            </div>
          </div>
        )}

        {activeTab === "suitability" && (
          <div className="space-y-3">
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">Why AI Is Necessary</h2>
              <p className="mt-1">{uc.ai_assessment.necessity}</p>
            </div>
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">
                Non-AI / Simpler Alternatives
              </h2>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.ai_assessment.alternatives.map((alt) => (
                  <li key={alt}>{alt}</li>
                ))}
              </ul>
            </div>
            <div>
              <span className="text-xs font-semibold uppercase text-slate-500">Risk Level: </span>
              <Badge label={uc.ai_assessment.risk_level} className="bg-amber-50 text-amber-800 border-amber-200" />
            </div>
          </div>
        )}

        {activeTab === "data" && (
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">Systems of Record</h2>
              <ul className="mt-1 list-disc pl-5 text-xs space-y-1">
                {uc.data.systems_of_record.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            </div>
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">Demo Dataset</h2>
              <p className="mt-1 text-xs">{uc.data.demo_dataset}</p>
            </div>
            <div>
              <h2 className="text-xs font-semibold uppercase text-emerald-700">Prompt Allowed</h2>
              <ul className="mt-1 list-disc pl-5 text-xs space-y-1">
                {uc.data.prompt_allowed.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            </div>
            <div>
              <h2 className="text-xs font-semibold uppercase text-rose-700">Prompt Forbidden</h2>
              <ul className="mt-1 list-disc pl-5 text-xs space-y-1">
                {uc.data.prompt_forbidden.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {activeTab === "architecture" && (
          <div className="space-y-4">
            <div>
              <h2 className="text-xs font-semibold uppercase text-slate-500">
                Primary Pattern & Topology: <span className="font-mono text-indigo-700">{uc.topology.type}</span>
              </h2>
              <p className="mt-1 text-xs text-slate-700">{uc.topology.handoff}</p>
            </div>
            <div className="grid gap-3 sm:grid-cols-3">
              {uc.topology.roles.map((r) => (
                <div key={r.name} className="rounded border border-slate-200 bg-slate-50 p-3">
                  <div className="font-mono text-xs font-semibold text-indigo-700">{r.name}</div>
                  <p className="mt-1 text-xs text-slate-600">{r.responsibility}</p>
                </div>
              ))}
            </div>
            <div className="grid gap-3 sm:grid-cols-2 text-xs pt-2 border-t border-slate-100">
              <div>
                <strong>Week-One Stack:</strong> {uc.stack.week_one}
              </div>
              <div>
                <strong>Production Direction:</strong> {uc.stack.production_direction}
              </div>
            </div>
          </div>
        )}

        {activeTab === "models" && (
          <div className="space-y-3 text-xs">
            <div>
              <strong>Recommended Framework:</strong>{" "}
              <span className="font-mono text-indigo-700">{uc.frameworks.recommended}</span>
            </div>
            <div>
              <strong>Also Compatible:</strong> {uc.frameworks.also.join(", ") || "None"}
            </div>
            <div>
              <strong>Technologies:</strong> {uc.technologies.join(", ") || "—"}
            </div>
            <div>
              <strong>Algorithms:</strong> {uc.algorithms.join(", ") || "—"}
            </div>
          </div>
        )}

        {activeTab === "workflow" && (
          <div className="space-y-3">
            <h2 className="text-xs font-semibold uppercase text-slate-500">Operational Handoff</h2>
            <p className="text-sm text-slate-700">{uc.topology.handoff}</p>
            <h2 className="text-xs font-semibold uppercase text-slate-500 pt-2">State Contract</h2>
            <div className="grid gap-3 sm:grid-cols-3 text-xs">
              <div>
                <strong>Session:</strong> {uc.state.session.join("; ") || "None"}
              </div>
              <div>
                <strong>Case:</strong> {uc.state.case.join("; ") || "None"}
              </div>
              <div>
                <strong>Never Store:</strong> {uc.state.never_store.join("; ")}
              </div>
            </div>
          </div>
        )}

        {activeTab === "build" && (
          <div className="space-y-3 text-xs">
            <h2 className="text-xs font-semibold uppercase text-slate-500">Week-One Slice</h2>
            <div className="grid gap-2 sm:grid-cols-2">
              <div><strong>User:</strong> {uc.week_one.user}</div>
              <div><strong>Source:</strong> {uc.week_one.source}</div>
              <div><strong>Decision:</strong> {uc.week_one.decision}</div>
              <div><strong>Deliverable:</strong> {uc.week_one.deliverable}</div>
            </div>
            <div className="pt-2">
              <strong className="text-rose-700">Explicit Non-Goals:</strong>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.week_one.non_goals.map((ng) => (
                  <li key={ng}>{ng}</li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {activeTab === "evaluation" && (
          <div className="space-y-4">
            <div className="text-xs space-y-1">
              <div><strong>Golden Set:</strong> {uc.evaluation.golden_set}</div>
              <div><strong>Baseline:</strong> {uc.evaluation.baseline}</div>
            </div>
            <div className="overflow-x-auto rounded border border-slate-200">
              <table className="min-w-full divide-y divide-slate-200 text-xs">
                <thead className="bg-slate-50 text-left font-semibold text-slate-600">
                  <tr>
                    <th className="px-3 py-2">Metric</th>
                    <th className="px-3 py-2">Definition</th>
                    <th className="px-3 py-2">Demo Bar</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {uc.evaluation.metrics.map((m) => (
                    <tr key={m.name}>
                      <td className="px-3 py-2 font-mono font-medium text-slate-900">{m.name}</td>
                      <td className="px-3 py-2 text-slate-700">{m.definition}</td>
                      <td className="px-3 py-2 font-medium text-indigo-700">{m.demo_bar}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === "security" && (
          <div className="grid gap-4 md:grid-cols-2 text-xs">
            <div>
              <h2 className="font-semibold uppercase text-emerald-700">In Scope</h2>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.boundary.in_scope.map((x) => <li key={x}>{x}</li>)}
              </ul>
            </div>
            <div>
              <h2 className="font-semibold uppercase text-rose-700">Out of Scope</h2>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.boundary.out_of_scope.map((x) => <li key={x}>{x}</li>)}
              </ul>
            </div>
            <div>
              <h2 className="font-semibold uppercase text-slate-600">Reads & Writes</h2>
              <p className="mt-1"><strong>Reads:</strong> {uc.boundary.reads.join("; ")}</p>
              <p className="mt-1">
                <strong>Writes:</strong> {uc.boundary.writes.length ? uc.boundary.writes.join("; ") : "None (draft-only)"}
              </p>
            </div>
            <div>
              <h2 className="font-semibold uppercase text-amber-700">Human Gates</h2>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.boundary.human_gates.map((x) => <li key={x}>{x}</li>)}
              </ul>
            </div>
            <div>
              <h2 className="font-semibold uppercase text-slate-600">Mandatory Refusals</h2>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.controls.refusals.map((x) => <li key={x}>{x}</li>)}
              </ul>
            </div>
            <div>
              <h2 className="font-semibold uppercase text-slate-600">Audit Fields & Regulations</h2>
              <p className="mt-1 font-mono text-[11px]">{uc.controls.audit.join(", ")}</p>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.controls.regulations.map((x) => <li key={x}>{x}</li>)}
              </ul>
            </div>
          </div>
        )}

        {activeTab === "resources" && (
          <div className="space-y-2 text-xs">
            {uc.references.map((r) => (
              <div key={r.url} className="rounded border border-slate-200 p-3">
                <a
                  href={r.url}
                  target="_blank"
                  rel="noreferrer"
                  className="font-medium text-indigo-700 hover:underline"
                >
                  {r.title}
                </a>
                <p className="mt-1 text-slate-600">{r.use}</p>
              </div>
            ))}
          </div>
        )}

        {activeTab === "roadmap" && (
          <div className="space-y-3 text-xs">
            <div>
              <strong>Production Direction:</strong> {uc.stack.production_direction}
            </div>
            <div>
              <strong>Version History:</strong>
              <ul className="mt-1 list-disc pl-5 space-y-1">
                {uc.versions.map((v) => (
                  <li key={v.content_hash}>
                    v{v.version_label} · <span className="font-mono">{v.content_hash.slice(0, 12)}</span> ·{" "}
                    {new Date(v.created_at).toLocaleString()}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </section>
    </div>
  );
};
