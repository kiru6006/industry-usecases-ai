import React, { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api } from "../../services/api";
import { Badge, SensitivityBadge, TierBadge } from "../../components/Badges";

export const IndustriesPage: React.FC = () => {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["industries", search],
    queryFn: () => api.industries(search || undefined),
  });

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Industry Explorer</h1>
          <p className="text-xs text-slate-600">
            Configurable taxonomy of industries, buyers, liability climates, and canonical sectors.
          </p>
        </div>
        <input
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Filter industries..."
          className="w-full sm:w-64 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm"
        />
      </div>

      {isLoading ? (
        <div className="text-sm text-slate-500">Loading industries...</div>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold text-slate-600">
              <tr>
                <th className="px-4 py-2.5">Industry</th>
                <th className="px-4 py-2.5">Primary Buyer</th>
                <th className="px-4 py-2.5">Sensitivity</th>
                <th className="px-4 py-2.5">Sectors</th>
                <th className="px-4 py-2.5">Dossiers</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data?.items.map((ind) => (
                <tr key={ind.id} className="hover:bg-slate-50">
                  <td className="px-4 py-2.5">
                    <Link to={`/industries/${ind.id}`} className="font-medium text-indigo-700 hover:underline">
                      {ind.name}
                    </Link>
                    <p className="text-xs text-slate-500 line-clamp-1">{ind.summary}</p>
                  </td>
                  <td className="px-4 py-2.5 text-xs text-slate-700">{ind.buyer}</td>
                  <td className="px-4 py-2.5">
                    <SensitivityBadge value={ind.default_sensitivity} />
                  </td>
                  <td className="px-4 py-2.5 text-xs text-slate-700">{ind.sector_count}</td>
                  <td className="px-4 py-2.5 text-xs font-medium text-slate-900">{ind.use_case_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export const IndustryDetailPage: React.FC = () => {
  const { slug = "" } = useParams();
  const { data: ind, isLoading, error } = useQuery({
    queryKey: ["industry", slug],
    queryFn: () => api.industry(slug),
    enabled: Boolean(slug),
  });

  if (isLoading) return <div className="text-sm text-slate-500">Loading industry...</div>;
  if (error || !ind) return <div className="text-sm text-rose-600">Industry not found.</div>;

  return (
    <div className="space-y-6">
      <div className="text-xs text-slate-500">
        <Link to="/industries" className="hover:underline">
          Industries
        </Link>{" "}
        / <span className="text-slate-800 font-medium">{ind.name}</span>
      </div>

      <section className="rounded-lg border border-slate-200 bg-white p-5 space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-xl font-semibold text-slate-900">{ind.name}</h1>
          <SensitivityBadge value={ind.default_sensitivity} />
          <Badge label={ind.id} className="bg-slate-100 text-slate-600 border-slate-200 font-mono" />
        </div>
        <p className="text-sm text-slate-700">{ind.summary}</p>
        <div className="grid gap-3 sm:grid-cols-2 text-xs pt-2 border-t border-slate-100">
          <div>
            <span className="font-semibold text-slate-700">Primary Buyer: </span>
            <span className="text-slate-600">{ind.buyer}</span>
          </div>
          <div>
            <span className="font-semibold text-slate-700">Liability Climate: </span>
            <span className="text-slate-600">{ind.liability_statement}</span>
          </div>
        </div>
        {ind.regulations.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {ind.regulations.map((reg) => (
              <Badge key={reg} label={reg} className="bg-amber-50 text-amber-800 border-amber-200" />
            ))}
          </div>
        )}
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-semibold text-slate-900">
          Canonical Sectors ({ind.sectors.length})
        </h2>
        {ind.sectors.length === 0 ? (
          <p className="text-xs text-slate-500">
            No sectors seeded yet for this expanded industry group.
          </p>
        ) : (
          <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
            <table className="min-w-full divide-y divide-slate-200 text-xs">
              <thead className="bg-slate-50 text-left font-semibold text-slate-600">
                <tr>
                  <th className="px-3 py-2">Sector</th>
                  <th className="px-3 py-2">First Job</th>
                  <th className="px-3 py-2">System of Record</th>
                  <th className="px-3 py-2">Pattern</th>
                  <th className="px-3 py-2">Week-One Boundary</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {ind.sectors.map((s) => (
                  <tr key={s.id}>
                    <td className="px-3 py-2 font-medium text-slate-900 whitespace-nowrap">
                      {s.name}
                      <div className="mt-1">
                        <SensitivityBadge value={s.sensitivity} />
                      </div>
                    </td>
                    <td className="px-3 py-2 text-slate-700">{s.first_job}</td>
                    <td className="px-3 py-2 text-slate-600">{s.system_of_record}</td>
                    <td className="px-3 py-2 font-mono text-indigo-700">{s.default_pattern}</td>
                    <td className="px-3 py-2 text-slate-700">{s.week_one_boundary}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-semibold text-slate-900">
          Use-Case Dossiers ({ind.use_cases.length})
        </h2>
        {ind.use_cases.length === 0 ? (
          <p className="text-xs text-slate-500">No ready dossiers yet in this industry.</p>
        ) : (
          <div className="grid gap-3 md:grid-cols-2">
            {ind.use_cases.map((uc) => (
              <Link
                key={uc.id}
                to={`/use-cases/${uc.id}`}
                className="rounded-lg border border-slate-200 bg-white p-4 hover:border-indigo-300"
              >
                <div className="flex gap-1.5 mb-1.5">
                  <TierBadge value={uc.completeness_tier} />
                  <SensitivityBadge value={uc.sensitivity} />
                </div>
                <div className="text-sm font-semibold text-slate-900">{uc.title}</div>
                <p className="mt-1 text-xs text-slate-600">{uc.summary}</p>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
