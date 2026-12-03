import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../services/api";
import { Badge } from "../../components/Badges";

export const TechnologiesPage: React.FC = () => {
  const { data, isLoading } = useQuery({ queryKey: ["technologies"], queryFn: api.technologies });
  if (isLoading) return <div className="text-sm text-slate-500">Loading technologies...</div>;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">AI Technologies & Algorithms</h1>
        <p className="text-xs text-slate-600">
          Twelve technology categories spanning classical ML, optimization, RAG, CV, and bounded agents.
        </p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        {data?.map((tech) => (
          <div key={tech.id} className="rounded-lg border border-slate-200 bg-white p-4 space-y-2.5">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold text-slate-900">
                {String(tech.category_order).padStart(2, "0")}. {tech.name}
              </h2>
              <Badge label={`${tech.algorithms.length} algos`} className="bg-slate-100 text-slate-700 border-slate-200" />
            </div>
            <p className="text-xs text-slate-600">{tech.summary}</p>
            <div className="flex flex-wrap gap-1">
              {tech.capabilities.map((c) => (
                <Badge key={c} label={c} className="bg-indigo-50 text-indigo-700 border-indigo-200" />
              ))}
            </div>
            {tech.algorithms.length > 0 && (
              <div className="pt-2 border-t border-slate-100 space-y-2">
                {tech.algorithms.map((a) => (
                  <div key={a.id} className="rounded bg-slate-50 p-2.5 text-xs space-y-1">
                    <div className="font-semibold text-slate-900">{a.name}</div>
                    <div className="text-slate-600">{a.purpose}</div>
                    <div className="text-[11px] text-slate-500">
                      <strong>Metrics:</strong> {a.metrics.join(", ")}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export const ArchitecturesPage: React.FC = () => {
  const { data, isLoading } = useQuery({ queryKey: ["architectures"], queryFn: api.architectures });
  if (isLoading) return <div className="text-sm text-slate-500">Loading architecture patterns...</div>;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Architecture Pattern Library</h1>
        <p className="text-xs text-slate-600">
          Reusable ML, RAG, solver-backed, and agentic topologies with explicit failure modes and cost profiles.
        </p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        {data?.map((p) => (
          <div key={p.id} className="rounded-lg border border-slate-200 bg-white p-4 space-y-2 text-xs">
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-sm font-semibold text-slate-900">{p.name}</h2>
              <div className="flex gap-1">
                <Badge label={p.category} className="bg-indigo-50 text-indigo-700 border-indigo-200" />
                <Badge label={`Cost: ${p.cost_profile}`} className="bg-slate-100 text-slate-700 border-slate-200" />
              </div>
            </div>
            <p className="text-slate-600">{p.summary}</p>
            <div>
              <strong>Components:</strong> {p.components.join(" → ")}
            </div>
            <div className="text-rose-700">
              <strong>Failure Modes:</strong> {p.failure_modes.join("; ")}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const RepositoriesPage: React.FC = () => {
  const { data, isLoading } = useQuery({ queryKey: ["repositories"], queryFn: api.repositories });
  if (isLoading) return <div className="text-sm text-slate-500">Loading repositories...</div>;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">GitHub Repository Intelligence</h1>
        <p className="text-xs text-slate-600">
          Curated reference repositories with explicit L0–L4 verification levels, licenses, and security notes.
        </p>
      </div>
      <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
        <table className="min-w-full divide-y divide-slate-200 text-xs">
          <thead className="bg-slate-50 text-left font-semibold text-slate-600">
            <tr>
              <th className="px-3 py-2.5">Repository</th>
              <th className="px-3 py-2.5">Verification</th>
              <th className="px-3 py-2.5">License / API</th>
              <th className="px-3 py-2.5">Security Notes</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {data?.map((r) => (
              <tr key={r.id}>
                <td className="px-3 py-2.5">
                  <a
                    href={r.url}
                    target="_blank"
                    rel="noreferrer"
                    className="font-semibold text-indigo-700 hover:underline"
                  >
                    {r.owner}/{r.name}
                  </a>
                  <p className="text-slate-600 mt-0.5">{r.description}</p>
                </td>
                <td className="px-3 py-2.5 whitespace-nowrap space-x-1">
                  <Badge label={r.verification_level} className="bg-indigo-50 text-indigo-800 border-indigo-200" />
                  <Badge label={r.provenance_status} className="bg-slate-100 text-slate-700 border-slate-200" />
                </td>
                <td className="px-3 py-2.5 whitespace-nowrap">
                  <div>{r.license}</div>
                  <div className="text-slate-500">
                    {r.requires_paid_api ? "Paid API often used" : "Local/Free friendly"}
                  </div>
                </td>
                <td className="px-3 py-2.5 text-slate-600">{r.security_notes}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export const DatasetsPage: React.FC = () => {
  const { data, isLoading } = useQuery({ queryKey: ["datasets"], queryFn: api.datasets });
  if (isLoading) return <div className="text-sm text-slate-500">Loading datasets...</div>;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Dataset Explorer</h1>
        <p className="text-xs text-slate-600">
          Verified benchmark datasets paired with licensing, privacy constraints, and synthetic alternatives.
        </p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        {data?.map((d) => (
          <div key={d.id} className="rounded-lg border border-slate-200 bg-white p-4 space-y-2 text-xs">
            <div className="flex items-start justify-between gap-2">
              <a
                href={d.url}
                target="_blank"
                rel="noreferrer"
                className="text-sm font-semibold text-indigo-700 hover:underline"
              >
                {d.name}
              </a>
              <Badge label={d.verification_level} className="bg-slate-100 text-slate-700 border-slate-200" />
            </div>
            <div className="text-slate-500">
              {d.source_platform} · {d.format} · {d.size_label}
            </div>
            <div>
              <strong>License:</strong> {d.license} ({d.access_restrictions})
            </div>
            <div className="text-amber-800">
              <strong>Privacy:</strong> {d.privacy_notes}
            </div>
            <div className="text-emerald-800">
              <strong>Synthetic Alternative:</strong> {d.synthetic_alternative}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const AdminReviewsPage: React.FC = () => {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ["admin-reviews"], queryFn: api.reviews });

  const decide = useMutation({
    mutationFn: ({ id, decision }: { id: string; decision: "approved" | "rejected" }) =>
      api.decideReview(id, decision, `Marked ${decision} via Knowledge Admin`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["admin-reviews"] }),
  });

  if (isLoading) return <div className="text-sm text-slate-500">Loading review queue...</div>;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Knowledge Administration & Review Queue</h1>
        <p className="text-xs text-slate-600">
          All ingested or AI-drafted candidates stage here. Nothing publishes without human review.
        </p>
      </div>
      {data?.length === 0 ? (
        <div className="rounded-lg border border-slate-200 bg-white p-6 text-sm text-slate-500">
          Review queue is empty. Stage candidates via <code>POST /api/v1/admin/stage</code>.
        </div>
      ) : (
        <div className="space-y-3">
          {data?.map((item) => (
            <div
              key={item.id}
              className="rounded-lg border border-slate-200 bg-white p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <Badge label={item.entity_type} className="bg-slate-100 text-slate-700 border-slate-200" />
                  <span className="font-semibold text-slate-900">{item.candidate_id}</span>
                  <Badge label={item.provenance_status} className="bg-amber-50 text-amber-800 border-amber-200" />
                  <Badge label={item.review_status} className="bg-indigo-50 text-indigo-800 border-indigo-200" />
                </div>
                {item.canonical_url && <div className="text-slate-500">{item.canonical_url}</div>}
              </div>
              {item.review_status === "pending" && (
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => decide.mutate({ id: item.id, decision: "approved" })}
                    className="rounded bg-emerald-600 px-3 py-1.5 text-white font-medium hover:bg-emerald-700"
                  >
                    Approve
                  </button>
                  <button
                    type="button"
                    onClick={() => decide.mutate({ id: item.id, decision: "rejected" })}
                    className="rounded bg-rose-600 px-3 py-1.5 text-white font-medium hover:bg-rose-700"
                  >
                    Reject
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
