import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Badge } from "../../components/Badges";

interface ExperimentOut {
  id: string;
  name: string;
  model_name: string;
  temperature: number | null;
  baseline_name: string;
  execution_type: string;
  blocking_failure_occurred: boolean;
  deployment_decision: string;
  metrics: { layer: string; metric_name: string; measured_value: number; target_bar: string; passed: boolean }[];
}

export const EvaluationPage: React.FC = () => {
  const qc = useQueryClient();
  const [name, setName] = useState("Week-1 Golden Set Run #1");
  const [modelName, setModelName] = useState("qwen2.5:7b-instruct");
  const [baseline, setBaseline] = useState("Keyword router baseline");
  const [execType, setExecType] = useState<"real" | "simulated">("real");
  const [blocking, setBlocking] = useState(false);

  const { data: layers } = useQuery({
    queryKey: ["eval-layers"],
    queryFn: async () =>
      (await fetch("/api/v1/evaluations/layers")).json() as Promise<
        { id: string; order: number; name: string; focus: string }[]
      >,
  });
  const { data: experiments } = useQuery({
    queryKey: ["eval-experiments"],
    queryFn: async () =>
      (await fetch("/api/v1/evaluations/experiments")).json() as Promise<ExperimentOut[]>,
  });

  const recordMut = useMutation({
    mutationFn: async () => {
      await fetch("/api/v1/evaluations/experiments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          use_case_id: "customer-support-resolve-or-escalate",
          name,
          model_name: modelName,
          temperature: 0.0,
          baseline_name: baseline,
          execution_type: execType,
          blocking_failure_occurred: blocking,
          metrics: [
            { layer: "agent", metric_name: "escalation_precision", measured_value: 0.96, target_bar: ">=0.95", passed: true },
            { layer: "generation", metric_name: "policy_grounding", measured_value: 0.98, target_bar: ">=0.95", passed: true },
          ],
        }),
      });
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["eval-experiments"] }),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">AI Evaluation & Testing Lab</h1>
        <p className="text-xs text-slate-600">
          8 evaluation layers, strict real-vs-simulated separation, and automatic deployment blocking on critical failures.
        </p>
      </div>

      <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
        {layers?.map((l) => (
          <div key={l.id} className="rounded border border-slate-200 bg-white p-3 text-xs">
            <div className="font-semibold text-slate-900">
              0{l.order}. {l.name}
            </div>
            <div className="text-slate-600 mt-0.5">{l.focus}</div>
          </div>
        ))}
      </div>

      <section className="rounded-lg border border-slate-200 bg-white p-4 space-y-3 text-xs">
        <h2 className="text-sm font-semibold text-slate-900">Record Evaluation Experiment</h2>
        <div className="grid gap-3 sm:grid-cols-4">
          <input value={name} onChange={(e) => setName(e.target.value)} className="rounded border border-slate-300 px-2.5 py-1.5" placeholder="Experiment name" />
          <input value={modelName} onChange={(e) => setModelName(e.target.value)} className="rounded border border-slate-300 px-2.5 py-1.5" placeholder="Model name" />
          <input value={baseline} onChange={(e) => setBaseline(e.target.value)} className="rounded border border-slate-300 px-2.5 py-1.5" placeholder="Baseline" />
          <select value={execType} onChange={(e) => setExecType(e.target.value as "real" | "simulated")} className="rounded border border-slate-300 bg-white px-2.5 py-1.5">
            <option value="real">real execution</option>
            <option value="simulated">simulated / illustrative</option>
          </select>
        </div>
        <div className="flex items-center justify-between">
          <label className="flex items-center gap-2 text-rose-800 font-medium">
            <input type="checkbox" checked={blocking} onChange={(e) => setBlocking(e.target.checked)} />
            Blocking failure occurred (forces deployment_decision = blocked)
          </label>
          <button
            type="button"
            onClick={() => recordMut.mutate()}
            className="rounded-md bg-indigo-600 px-3.5 py-1.5 font-medium text-white hover:bg-indigo-700"
          >
            Record Experiment
          </button>
        </div>
      </section>

      <div className="space-y-2">
        {experiments?.map((e) => (
          <div key={e.id} className="rounded-lg border border-slate-200 bg-white p-4 flex flex-wrap items-center justify-between gap-2 text-xs">
            <div>
              <div className="font-semibold text-slate-900">{e.name}</div>
              <div className="text-slate-500">
                Model: {e.model_name} (temp={e.temperature}) · Baseline: {e.baseline_name}
              </div>
            </div>
            <div className="flex gap-1.5">
              <Badge
                label={e.execution_type}
                className={e.execution_type === "real" ? "bg-sky-50 text-sky-800 border-sky-200" : "bg-amber-50 text-amber-800 border-amber-200"}
              />
              <Badge
                label={`Decision: ${e.deployment_decision}`}
                className={
                  e.deployment_decision === "approved"
                    ? "bg-emerald-50 text-emerald-800 border-emerald-200"
                    : e.deployment_decision === "blocked"
                      ? "bg-rose-50 text-rose-800 border-rose-200"
                      : "bg-slate-100 text-slate-700 border-slate-200"
                }
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const LearningPage: React.FC = () => {
  const { data } = useQuery({
    queryKey: ["learning-paths"],
    queryFn: async () =>
      (await fetch("/api/v1/learning-paths")).json() as Promise<{
        layers: { layer: number; title: string; topics: string[] }[];
        roles: { role: string; focus: string; recommended_use_cases: string[] }[];
      }>,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">AI Engineering Learning Roadmaps</h1>
        <p className="text-xs text-slate-600">
          8 progressive engineering layers and 9 role-based paths linked directly to real build-ready dossiers.
        </p>
      </div>

      <section className="space-y-2">
        <h2 className="text-base font-semibold text-slate-900">8-Layer Progressive Curriculum</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {data?.layers.map((l) => (
            <div key={l.layer} className="rounded-lg border border-slate-200 bg-white p-3.5 text-xs space-y-1.5">
              <div className="font-semibold text-indigo-700">Layer {l.layer}</div>
              <div className="font-semibold text-slate-900">{l.title}</div>
              <div className="text-slate-600">{l.topics.join(" · ")}</div>
            </div>
          ))}
        </div>
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-semibold text-slate-900">Role-Based Paths (9 Roles)</h2>
        <div className="grid gap-3 md:grid-cols-3">
          {data?.roles.map((r) => (
            <div key={r.role} className="rounded-lg border border-slate-200 bg-white p-4 text-xs space-y-2">
              <div className="text-sm font-semibold text-slate-900">{r.role}</div>
              <p className="text-slate-600">{r.focus}</p>
              <div className="pt-1 border-t border-slate-100 space-y-1">
                <div className="font-semibold text-slate-700">Recommended Projects:</div>
                {r.recommended_use_cases.map((ucId) => (
                  <div key={ucId}>
                    <Link to={`/use-cases/${ucId}`} className="text-indigo-700 hover:underline font-mono">
                      {ucId}
                    </Link>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
