import React, { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { GitCompare } from "lucide-react";
import { api } from "../../services/api";
import { Badge, SensitivityBadge, TierBadge } from "../../components/Badges";

export const UseCasesPage: React.FC = () => {
  const [params, setParams] = useSearchParams();
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const navigate = useNavigate();

  const filters = {
    industry: params.get("industry") ?? undefined,
    sensitivity: params.get("sensitivity") ?? undefined,
    difficulty: params.get("difficulty") ?? undefined,
    pattern: params.get("pattern") ?? undefined,
    function: params.get("function") ?? undefined,
  };

  const { data, isLoading } = useQuery({
    queryKey: ["use-cases", filters],
    queryFn: () => api.useCases(filters),
  });

  const updateFilter = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value);
    else next.delete(key);
    setParams(next);
  };

  const toggleSelect = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">AI Use Case Library</h1>
          <p className="text-xs text-slate-600">
            Schema-validated dossiers and blueprints with explicit boundaries, human gates, and eval bars.
          </p>
        </div>
        {selectedIds.length >= 2 && (
          <button
            type="button"
            onClick={() => navigate(`/use-cases/compare?ids=${selectedIds.join(",")}`)}
            className="inline-flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-700"
          >
            <GitCompare className="h-3.5 w-3.5" /> Compare Selected ({selectedIds.length})
          </button>
        )}
      </div>

      {/* Filter Bar */}
      <div className="flex flex-wrap gap-2 rounded-lg border border-slate-200 bg-white p-3 text-xs">
        <select
          aria-label="Filter by sensitivity"
          value={filters.sensitivity ?? ""}
          onChange={(e) => updateFilter("sensitivity", e.target.value)}
          className="rounded border border-slate-300 bg-white px-2.5 py-1.5"
        >
          <option value="">All Sensitivities</option>
          <option value="public">public</option>
          <option value="internal">internal</option>
          <option value="confidential">confidential</option>
          <option value="regulated">regulated</option>
        </select>

        <select
          aria-label="Filter by difficulty"
          value={filters.difficulty ?? ""}
          onChange={(e) => updateFilter("difficulty", e.target.value)}
          className="rounded border border-slate-300 bg-white px-2.5 py-1.5"
        >
          <option value="">All Difficulties</option>
          <option value="beginner">beginner</option>
          <option value="intermediate">intermediate</option>
          <option value="advanced">advanced</option>
        </select>

        <select
          aria-label="Filter by pattern"
          value={filters.pattern ?? ""}
          onChange={(e) => updateFilter("pattern", e.target.value)}
          className="rounded border border-slate-300 bg-white px-2.5 py-1.5"
        >
          <option value="">All Patterns</option>
          <option value="single-tool-agent">single-tool-agent</option>
          <option value="extract-cite-verify">extract-cite-verify</option>
          <option value="retrieve-draft-escalate">retrieve-draft-escalate</option>
          <option value="role-crew">role-crew</option>
          <option value="supervisor">supervisor</option>
          <option value="solver-backed">solver-backed</option>
          <option value="counterparty">counterparty</option>
          <option value="ui-operator">ui-operator</option>
        </select>

        {Object.values(filters).some(Boolean) && (
          <button
            type="button"
            onClick={() => setParams(new URLSearchParams())}
            className="text-indigo-600 hover:underline px-2"
          >
            Clear filters
          </button>
        )}
      </div>

      {isLoading ? (
        <div className="text-sm text-slate-500">Loading use cases...</div>
      ) : data?.items.length === 0 ? (
        <div className="rounded-lg border border-slate-200 bg-white p-6 text-sm text-slate-500">
          No use cases match the active filters.
        </div>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold text-slate-600">
              <tr>
                <th className="px-3 py-2.5 w-10">Cmp</th>
                <th className="px-3 py-2.5">Use Case</th>
                <th className="px-3 py-2.5">Industry / Sector</th>
                <th className="px-3 py-2.5">Pattern</th>
                <th className="px-3 py-2.5">Badges</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data?.items.map((uc) => (
                <tr key={uc.id} className="hover:bg-slate-50">
                  <td className="px-3 py-2.5">
                    <input
                      type="checkbox"
                      aria-label={`Select ${uc.title} for comparison`}
                      checked={selectedIds.includes(uc.id)}
                      onChange={() => toggleSelect(uc.id)}
                      className="rounded border-slate-300"
                    />
                  </td>
                  <td className="px-3 py-2.5">
                    <Link to={`/use-cases/${uc.id}`} className="font-medium text-indigo-700 hover:underline">
                      {uc.title}
                    </Link>
                    <p className="text-xs text-slate-600 line-clamp-2">{uc.summary}</p>
                  </td>
                  <td className="px-3 py-2.5 text-xs text-slate-700 whitespace-nowrap">
                    <Link to={`/industries/${uc.industry}`} className="hover:underline">
                      {uc.industry}
                    </Link>{" "}
                    / <span className="text-slate-500">{uc.sector}</span>
                  </td>
                  <td className="px-3 py-2.5 text-xs font-mono text-indigo-700 whitespace-nowrap">
                    {uc.primary_pattern}
                  </td>
                  <td className="px-3 py-2.5">
                    <div className="flex flex-wrap gap-1">
                      <TierBadge value={uc.completeness_tier} />
                      <SensitivityBadge value={uc.sensitivity} />
                      <Badge label={uc.difficulty} className="bg-slate-100 text-slate-700 border-slate-200" />
                      <Badge label={uc.verification_level} className="bg-slate-100 text-slate-700 border-slate-200" />
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
