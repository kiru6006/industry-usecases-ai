import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { AlertTriangle, CheckCircle2, XCircle } from "lucide-react";

interface AssessResult {
  is_ai_recommended: boolean;
  recommended_approach: string;
  rationale: string;
  suggested_patterns: string[];
  matched_use_cases: { id: string; title: string; summary: string }[];
}

interface FeasibilityResult {
  id: string;
  weighted_score: number;
  verdict: string;
  is_ai_recommended: boolean;
  regulatory_gates: string[];
}

const SITUATIONS = [
  { value: "fixed_rules", label: "Fixed business rules (deterministic)" },
  { value: "repetitive_transfer", label: "Repetitive structured data transfer" },
  { value: "simple_reporting", label: "Simple reporting / SQL aggregation" },
  { value: "numeric_prediction", label: "Predicting future numeric values / classes" },
  { value: "unstructured_docs", label: "Extracting fields from unstructured documents" },
  { value: "knowledge_search", label: "Searching organizational policies & docs" },
  { value: "resource_allocation", label: "Allocating limited resources / scheduling" },
  { value: "draft_generation", label: "Drafting customer or analyst communications" },
  { value: "multistep_decisions", label: "Dynamic multi-step routing & tool use" },
  { value: "irreversible_actions", label: "Sensitive or irreversible actions" },
];

export const FinderPage: React.FC = () => {
  const [industry, setIndustry] = useState("customer-service");
  const [situation, setSituation] = useState("knowledge_search");
  const [problem, setProblem] = useState("Support agents spend too long searching policy wikis for edge-case tickets.");
  const [sensitivity, setSensitivity] = useState("internal");
  const [irreversible, setIrreversible] = useState(false);

  const [dims, setDims] = useState({
    business_value: 80,
    data_readiness: 65,
    ai_suitability: 80,
    technical_feasibility: 75,
    risk_controllability: 70,
    measurable_outcomes: 80,
  });

  const assessMut = useMutation({
    mutationFn: async () => {
      const res = await fetch("/api/v1/ai/assess", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ industry, situation_type: situation, problem_statement: problem }),
      });
      return res.json() as Promise<AssessResult>;
    },
  });

  const feasMut = useMutation({
    mutationFn: async () => {
      const res = await fetch("/api/v1/ai/feasibility", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          industry,
          problem_statement: problem,
          sensitivity,
          irreversible_actions: irreversible,
          ...dims,
        }),
      });
      return res.json() as Promise<FeasibilityResult>;
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">AI Opportunity Finder & Feasibility Calculator</h1>
        <p className="text-xs text-slate-600">
          Deterministic AI Necessity Matrix (explicitly recommends conventional software when AI is unnecessary) plus
          weighted feasibility scoring with independent regulatory hard-gates.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Necessity Assessment */}
        <section className="rounded-lg border border-slate-200 bg-white p-5 space-y-4">
          <h2 className="text-sm font-semibold text-slate-900">1. AI Necessity Decision Matrix</h2>
          <div className="space-y-3 text-xs">
            <div>
              <label className="block font-medium text-slate-700 mb-1">Industry Slug</label>
              <input
                value={industry}
                onChange={(e) => setIndustry(e.target.value)}
                className="w-full rounded border border-slate-300 px-2.5 py-1.5"
              />
            </div>
            <div>
              <label className="block font-medium text-slate-700 mb-1">Business Situation</label>
              <select
                value={situation}
                onChange={(e) => setSituation(e.target.value)}
                className="w-full rounded border border-slate-300 bg-white px-2.5 py-1.5"
              >
                {SITUATIONS.map((s) => (
                  <option key={s.value} value={s.value}>
                    {s.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block font-medium text-slate-700 mb-1">Problem Statement</label>
              <textarea
                rows={3}
                value={problem}
                onChange={(e) => setProblem(e.target.value)}
                className="w-full rounded border border-slate-300 px-2.5 py-1.5"
              />
            </div>
            <button
              type="button"
              onClick={() => assessMut.mutate()}
              className="rounded-md bg-indigo-600 px-3.5 py-2 font-medium text-white hover:bg-indigo-700"
            >
              Assess AI Necessity
            </button>
          </div>

          {assessMut.data && (
            <div className="rounded-md border border-slate-200 bg-slate-50 p-3.5 space-y-2 text-xs">
              <div className="flex items-center gap-2 font-semibold text-slate-900">
                {assessMut.data.is_ai_recommended ? (
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                ) : (
                  <XCircle className="h-4 w-4 text-amber-600" />
                )}
                {assessMut.data.recommended_approach}
              </div>
              <p className="text-slate-600">{assessMut.data.rationale}</p>
              {assessMut.data.matched_use_cases.length > 0 && (
                <div className="pt-2 border-t border-slate-200">
                  <div className="font-semibold text-slate-700 mb-1">Matched Catalog Dossiers:</div>
                  <ul className="space-y-1">
                    {assessMut.data.matched_use_cases.map((m) => (
                      <li key={m.id}>
                        <Link to={`/use-cases/${m.id}`} className="text-indigo-700 hover:underline font-medium">
                          {m.title}
                        </Link>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </section>

        {/* Feasibility Calculator */}
        <section className="rounded-lg border border-slate-200 bg-white p-5 space-y-4">
          <h2 className="text-sm font-semibold text-slate-900">2. Feasibility & Regulatory Hard-Gate Calculator</h2>
          <div className="space-y-2.5 text-xs">
            <div className="flex flex-wrap gap-4">
              <label className="flex items-center gap-2">
                <span className="font-medium text-slate-700">Sensitivity:</span>
                <select
                  value={sensitivity}
                  onChange={(e) => setSensitivity(e.target.value)}
                  className="rounded border border-slate-300 bg-white px-2 py-1"
                >
                  <option value="public">public</option>
                  <option value="internal">internal</option>
                  <option value="confidential">confidential</option>
                  <option value="regulated">regulated</option>
                </select>
              </label>
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={irreversible}
                  onChange={(e) => setIrreversible(e.target.checked)}
                />
                <span className="font-medium text-slate-700">Irreversible / outward actions</span>
              </label>
            </div>

            {(Object.keys(dims) as (keyof typeof dims)[]).map((key) => (
              <div key={key} className="space-y-0.5">
                <div className="flex justify-between">
                  <span className="capitalize text-slate-700">{key.replace(/_/g, " ")}</span>
                  <span className="font-mono font-semibold">{dims[key]}</span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={dims[key]}
                  onChange={(e) => setDims((p) => ({ ...p, [key]: Number(e.target.value) }))}
                  className="w-full"
                />
              </div>
            ))}

            <button
              type="button"
              onClick={() => feasMut.mutate()}
              className="rounded-md bg-slate-900 px-3.5 py-2 font-medium text-white hover:bg-slate-800"
            >
              Compute & Save Feasibility Score
            </button>
          </div>

          {feasMut.data && (
            <div className="rounded-md border border-slate-200 bg-slate-50 p-3.5 space-y-2 text-xs">
              <div className="flex items-baseline justify-between">
                <span className="text-2xl font-bold text-slate-900">{feasMut.data.weighted_score} / 100</span>
                <span className="font-semibold text-indigo-700">{feasMut.data.verdict}</span>
              </div>
              {feasMut.data.regulatory_gates.length > 0 && (
                <div className="rounded border border-amber-200 bg-amber-50 p-2.5 space-y-1 text-amber-900">
                  <div className="flex items-center gap-1.5 font-semibold">
                    <AlertTriangle className="h-4 w-4 text-amber-600" /> Independent Approval Gates
                  </div>
                  {feasMut.data.regulatory_gates.map((g) => (
                    <div key={g}>• {g}</div>
                  ))}
                </div>
              )}
            </div>
          )}
        </section>
      </div>
    </div>
  );
};
