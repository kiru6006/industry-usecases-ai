import React, { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, FileText, Plus } from "lucide-react";
import { api } from "../../services/api";
import { Badge } from "../../components/Badges";

export const WorkspacePage: React.FC = () => {
  const qc = useQueryClient();
  const [params] = useSearchParams();
  const preselectedUc = params.get("useCase") ?? "customer-support-resolve-or-escalate";

  const [name, setName] = useState("New Engineering Blueprint PoC");
  const [useCaseId, setUseCaseId] = useState(preselectedUc);
  const [scope, setScope] = useState("poc");
  const [activeProjectId, setActiveProjectId] = useState<string | null>(null);
  const [activeDocCode, setActiveDocCode] = useState("DOC-01");
  const [draftText, setDraftText] = useState<string | null>(null);

  const { data: useCases } = useQuery({ queryKey: ["use-cases", "all"], queryFn: () => api.useCases({}) });
  const { data: projects } = useQuery({ queryKey: ["projects"], queryFn: api.projects });

  const selectedId = activeProjectId ?? projects?.[0]?.id ?? null;

  const { data: activeProject } = useQuery({
    queryKey: ["project", selectedId],
    queryFn: () => api.project(selectedId!),
    enabled: Boolean(selectedId),
  });

  const createMut = useMutation({
    mutationFn: () => api.createProject({ name, use_case_id: useCaseId || null, scope }),
    onSuccess: (p) => {
      qc.invalidateQueries({ queryKey: ["projects"] });
      setActiveProjectId(p.id);
      setActiveDocCode("DOC-01");
      setDraftText(null);
    },
  });

  const saveDocMut = useMutation({
    mutationFn: ({ docCode, content }: { docCode: string; content: string }) =>
      api.updateProjectDoc(selectedId!, docCode, content),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["project", selectedId] });
      setDraftText(null);
    },
  });

  const downloadBundleMarkdown = () => {
    if (!activeProject) return;
    const combined = activeProject.documents
      .map((d) => `${d.content_markdown}\n\n---\n`)
      .join("\n");
    const blob = new Blob([combined], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${activeProject.use_case_id ?? activeProject.id}-all-14-specs.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const currentDoc = activeProject?.documents.find((d) => d.doc_code === activeDocCode);
  const editorValue = draftText ?? currentDoc?.content_markdown ?? "";

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Engineering Workspace</h1>
          <p className="text-xs text-slate-600">
            Pre-seeded with sample projects. Generate all 14 engineering documents (DOC-01..DOC-14) and export full specs.
          </p>
        </div>
        {activeProject && (
          <button
            type="button"
            onClick={downloadBundleMarkdown}
            className="inline-flex items-center gap-1.5 rounded-md bg-slate-900 px-3.5 py-2 text-xs font-medium text-white hover:bg-slate-800"
          >
            <Download className="h-3.5 w-3.5" /> Export All 14 Specs (.md)
          </button>
        )}
      </div>

      {/* Saved Projects Switcher */}
      {projects && projects.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {projects.map((p) => (
            <button
              key={p.id}
              type="button"
              onClick={() => {
                setActiveProjectId(p.id);
                setActiveDocCode("DOC-01");
                setDraftText(null);
              }}
              className={`rounded-md border px-3 py-1.5 text-xs font-medium ${
                selectedId === p.id
                  ? "border-indigo-600 bg-indigo-50 text-indigo-700"
                  : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
              }`}
            >
              {p.name} ({p.scope.toUpperCase()})
            </button>
          ))}
        </div>
      )}

      {/* Create Project Bar */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 flex flex-wrap items-end gap-3 text-xs">
        <div className="flex-1 min-w-48">
          <label className="block font-medium text-slate-700 mb-1">New Project Name</label>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full rounded border border-slate-300 px-2.5 py-1.5"
          />
        </div>
        <div className="min-w-52">
          <label className="block font-medium text-slate-700 mb-1">Linked Dossier</label>
          <select
            value={useCaseId}
            onChange={(e) => setUseCaseId(e.target.value)}
            className="w-full rounded border border-slate-300 bg-white px-2.5 py-1.5"
          >
            <option value="">Custom (no linked dossier)</option>
            {useCases?.items.map((u) => (
              <option key={u.id} value={u.id}>
                {u.title}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block font-medium text-slate-700 mb-1">Scope</label>
          <select
            value={scope}
            onChange={(e) => setScope(e.target.value)}
            className="rounded border border-slate-300 bg-white px-2.5 py-1.5"
          >
            <option value="poc">PoC</option>
            <option value="mvp">MVP</option>
            <option value="research">Research</option>
            <option value="enterprise">Enterprise</option>
          </select>
        </div>
        <button
          type="button"
          onClick={() => createMut.mutate()}
          className="inline-flex items-center gap-1 rounded-md bg-indigo-600 px-3.5 py-1.5 font-medium text-white hover:bg-indigo-700"
        >
          <Plus className="h-3.5 w-3.5" /> Create & Generate 14 Docs
        </button>
      </section>

      {activeProject && (
        <div className="grid gap-4 lg:grid-cols-4">
          <aside className="rounded-lg border border-slate-200 bg-white p-3 space-y-1">
            <div className="text-xs font-semibold text-slate-700 px-2 pb-1 border-b border-slate-100">
              {activeProject.name} ({activeProject.scope.toUpperCase()})
            </div>
            {activeProject.documents.map((doc) => (
              <button
                key={doc.doc_code}
                type="button"
                onClick={() => {
                  setActiveDocCode(doc.doc_code);
                  setDraftText(null);
                }}
                className={`w-full text-left flex items-center gap-2 rounded px-2 py-1.5 text-xs ${
                  activeDocCode === doc.doc_code
                    ? "bg-indigo-50 text-indigo-700 font-medium"
                    : "text-slate-600 hover:bg-slate-50"
                }`}
              >
                <FileText className="h-3.5 w-3.5 shrink-0" />
                <span className="truncate">
                  {doc.doc_code} · {doc.title}
                </span>
              </button>
            ))}
          </aside>

          <section className="lg:col-span-3 rounded-lg border border-slate-200 bg-white p-4 space-y-3">
            {currentDoc && (
              <>
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <h2 className="text-sm font-semibold text-slate-900">
                      {currentDoc.doc_code} — {currentDoc.title}
                    </h2>
                    <Badge
                      label={`v${currentDoc.version} · ${currentDoc.provenance_status}`}
                      className="bg-slate-100 text-slate-700 border-slate-200"
                    />
                  </div>
                  <button
                    type="button"
                    disabled={draftText === null}
                    onClick={() =>
                      saveDocMut.mutate({ docCode: currentDoc.doc_code, content: editorValue })
                    }
                    className="rounded bg-indigo-600 px-3 py-1 text-xs font-medium text-white disabled:opacity-40 hover:bg-indigo-700"
                  >
                    Save Changes
                  </button>
                </div>
                <textarea
                  rows={16}
                  value={editorValue}
                  onChange={(e) => setDraftText(e.target.value)}
                  className="w-full rounded border border-slate-300 p-3 font-mono text-xs leading-relaxed"
                />
              </>
            )}
          </section>
        </div>
      )}
    </div>
  );
};
