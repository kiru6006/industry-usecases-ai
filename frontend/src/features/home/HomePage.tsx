import React from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ArrowRight } from "lucide-react";
import { api } from "../../services/api";
import { Badge, SensitivityBadge, TierBadge } from "../../components/Badges";

export const HomePage: React.FC = () => {
  const { data: industries } = useQuery({
    queryKey: ["industries"],
    queryFn: () => api.industries(),
  });
  const { data: useCases } = useQuery({
    queryKey: ["use-cases", "featured"],
    queryFn: () => api.useCases({}),
  });
  const { data: functions } = useQuery({
    queryKey: ["business-functions"],
    queryFn: api.businessFunctions,
  });

  return (
    <div className="space-y-8">
      <section className="rounded-lg border border-slate-200 bg-white p-6">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
          Industry Agent Studio — AI UseCase Atlas
        </h1>
        <p className="mt-2 max-w-3xl text-sm text-slate-600">
          Discover real industry problems, verify whether AI is actually necessary, and leave with an
          executable engineering dossier: system boundary, human gates, agent or solver topology,
          synthetic demo dataset, and evaluation bar.
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          <Link
            to="/industries"
            className="inline-flex items-center gap-1.5 rounded-md bg-indigo-600 px-3.5 py-2 text-sm font-medium text-white hover:bg-indigo-700"
          >
            Explore Industries <ArrowRight className="h-4 w-4" />
          </Link>
          <Link
            to="/use-cases"
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Browse Dossiers
          </Link>
          <Link
            to="/start"
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            30-Min Engineer Start
          </Link>
        </div>
      </section>

      {/* Featured Build-Ready Dossiers */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900">Build-Ready Engineering Dossiers</h2>
          <Link to="/use-cases" className="text-xs font-medium text-indigo-600 hover:underline">
            View all ({useCases?.total ?? 0})
          </Link>
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          {useCases?.items.map((uc) => (
            <Link
              key={uc.id}
              to={`/use-cases/${uc.id}`}
              className="rounded-lg border border-slate-200 bg-white p-4 hover:border-indigo-300 transition-colors flex flex-col justify-between"
            >
              <div>
                <div className="flex flex-wrap items-center gap-1.5 mb-2">
                  <TierBadge value={uc.completeness_tier} />
                  <SensitivityBadge value={uc.sensitivity} />
                  <Badge label={uc.verification_level} className="bg-slate-100 text-slate-700 border-slate-200" />
                </div>
                <h3 className="text-sm font-semibold text-slate-900">{uc.title}</h3>
                <p className="mt-1 text-xs text-slate-600 line-clamp-3">{uc.summary}</p>
              </div>
              <div className="mt-3 pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
                <span>
                  {uc.industry} / {uc.sector}
                </span>
                <span className="font-mono text-indigo-700">{uc.primary_pattern}</span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Configurable Industry Strip */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900">
            Industries ({industries?.total ?? 0})
          </h2>
          <Link to="/industries" className="text-xs font-medium text-indigo-600 hover:underline">
            Full taxonomy table
          </Link>
        </div>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
          {industries?.items.slice(0, 12).map((ind) => (
            <Link
              key={ind.id}
              to={`/industries/${ind.id}`}
              className="rounded-md border border-slate-200 bg-white px-3 py-2.5 hover:border-indigo-300 transition-colors"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-sm font-medium text-slate-900">{ind.name}</span>
                <SensitivityBadge value={ind.default_sensitivity} />
              </div>
              <div className="mt-1 text-xs text-slate-500">
                {ind.sector_count} sectors · {ind.use_case_count} dossiers
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Cross-Industry Business Functions */}
      <section className="space-y-3">
        <h2 className="text-base font-semibold text-slate-900">Cross-Industry Business Functions</h2>
        <div className="flex flex-wrap gap-2">
          {functions?.items.map((fn) => (
            <Link
              key={fn.id}
              to={`/use-cases?function=${encodeURIComponent(fn.id)}`}
              className="rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-medium text-slate-700 hover:border-indigo-300 hover:text-indigo-700"
            >
              {fn.name} {fn.use_case_count > 0 ? `(${fn.use_case_count})` : ""}
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
};
