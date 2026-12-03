import React from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api } from "../../services/api";
import { SensitivityBadge, TierBadge } from "../../components/Badges";

export const ComparePage: React.FC = () => {
  const [params] = useSearchParams();
  const ids = (params.get("ids") ?? "")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

  const { data, isLoading } = useQuery({
    queryKey: ["compare", ids],
    queryFn: () => api.compareUseCases(ids),
    enabled: ids.length >= 2,
  });

  if (ids.length < 2) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 space-y-2">
        <h1 className="text-lg font-semibold text-slate-900">Compare Use Cases</h1>
        <p className="text-sm text-slate-600">
          Select 2 to 4 use cases in the{" "}
          <Link to="/use-cases" className="text-indigo-600 hover:underline">
            Use Case Library
          </Link>{" "}
          to compare boundaries, topologies, human gates, and evaluation bars side by side.
        </p>
      </div>
    );
  }

  if (isLoading) return <div className="text-sm text-slate-500">Loading comparison...</div>;

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold text-slate-900">Side-by-Side Dossier Comparison</h1>
      <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
        <table className="min-w-full divide-y divide-slate-200 text-xs">
          <thead className="bg-slate-50 text-left font-semibold text-slate-700">
            <tr>
              <th className="px-3 py-2.5 w-40">Attribute</th>
              {data?.map((uc) => (
                <th key={uc.id} className="px-3 py-2.5">
                  <Link to={`/use-cases/${uc.id}`} className="text-indigo-700 hover:underline">
                    {uc.title}
                  </Link>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            <tr>
              <td className="px-3 py-2 font-semibold text-slate-600">Tier & Sensitivity</td>
              {data?.map((uc) => (
                <td key={uc.id} className="px-3 py-2 space-x-1">
                  <TierBadge value={uc.completeness_tier} />
                  <SensitivityBadge value={uc.sensitivity} />
                </td>
              ))}
            </tr>
            <tr>
              <td className="px-3 py-2 font-semibold text-slate-600">Primary Pattern</td>
              {data?.map((uc) => (
                <td key={uc.id} className="px-3 py-2 font-mono text-indigo-700">
                  {uc.primary_pattern}
                </td>
              ))}
            </tr>
            <tr>
              <td className="px-3 py-2 font-semibold text-slate-600">Writes</td>
              {data?.map((uc) => (
                <td key={uc.id} className="px-3 py-2">
                  {uc.boundary.writes.length ? uc.boundary.writes.join("; ") : "None (draft-only)"}
                </td>
              ))}
            </tr>
            <tr>
              <td className="px-3 py-2 font-semibold text-slate-600">Human Gates</td>
              {data?.map((uc) => (
                <td key={uc.id} className="px-3 py-2">
                  {uc.boundary.human_gates.join("; ")}
                </td>
              ))}
            </tr>
            <tr>
              <td className="px-3 py-2 font-semibold text-slate-600">Failure Blocking Demo</td>
              {data?.map((uc) => (
                <td key={uc.id} className="px-3 py-2 text-rose-800">
                  {uc.evaluation.failure_that_blocks_demo}
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
};
