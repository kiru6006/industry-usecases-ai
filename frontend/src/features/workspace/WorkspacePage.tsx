import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, FileText, Plus } from "lucide-react";
import { api } from "../../services/api";
import { Badge } from "../../components/Badges";

interface ProjectDoc {
  doc_code: string;
  title: string;
  content_markdown: string;
  provenance_status: string;
  version: number;
}

interface ProjectTask {
  id: string;
  phase: string;
  title: string;
  acceptance_criteria: string;
  status: string;
}

interface ProjectDetail {
  id: string;
  name: string;
  use_case_id: string | null;
  scope: string;
  status: string;
  documents: ProjectDoc[];
  tasks: ProjectTask[];
}

export const WorkspacePage: React.FC = () => {
  const qc = useQueryClient();
  const [name, setName] = useState("Contact-Center Triage PoC");
  const [useCaseId, setUseCaseId] = useState("customer-support-resolve-or-escalate");
  const [scope, setScope] = useState("poc");
  const [activeProjectId, setActiveProjectId] = useState<string | null>(null);
  const [activeDocCode, setActiveDocCode] = useState("DOC-01");
  const [draftText, setDraftText] = useState<string | null>(null);

  const { data: useCases } = useQuery({ queryKey: ["use-cases", "all"], queryFn: () => api.useCases({}) });
  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: async () => (await fetch("/api/v1/projects")).json() as Promise<ProjectDetail[]>,
  });

  const selectedId = activeProjectId ?? projects?.[0]?.id ?? null;

  const { data: activeProject } = useQuery({
    queryKey: ["project", selectedId],
    queryFn: async () => (await fetch(`/api/v1/projects/${selectedId}`)).json() as Promise<ProjectDetail>,
    enabled: Boolean(selectedId),
  });

  const createMut = useMutation({
    mutationFn: async () => {
      const res = await fetch("/api/v1/projects", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, use_case_id: useCaseId || null, scope }),
      });
      return res.json() as Promise<ProjectDetail>;
    },
    onSuccess: (p) => {
      qc.invalidateQueries({ queryKey: ["projects"] });
      setActiveProjectId(p.id);
      setActiveDocCode("DOC-01");
      setDraftText(null);
    },
  });

  const saveDocMut = useMutation({
    mutationFn: async ({ docCode, content }: { docCode: string; content: string }) => {
      await fetch(`/api/v1/projects/${selectedId}/documents/${docCode}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content_markdown: content }),
      });
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["project", selectedId] });
      setDraftText(null);
    },
  });

  const currentDoc = activeProject?.documents.find((d) => d.doc_code === activeDocCode);
  const editorValue = draftText ?? currentDoc?.content_markdown ?? "";

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Engineering Workspace</h1>
          <p className="text-xs text-slate-600">
            Generate all 14 standardized engineering documents (DOC-01..DOC-14) deterministically and export a coding kit ZIP.
          </p>
        </div>
        {selectedId && (
          <a
            href={`/api/v1/projects/${selectedId}/export`}
            className="inline-flex items-center gap-1.5 rounded-md bg-slate-900 px-3.5 py-2 text-xs font-medium text-white hover:bg-slate-800"
          >
            <Download className="h-3.5 w-3.5" /> Export Coding Kit ZIP
          </a>
        )}
      </div>

      {/* Create Project Bar */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 flex flex-wrap items-end gap-3 text-xs">
        <div className="flex-1 min-w-48">
          <label className="block font-medium text-slate-700 mb-1">Project Name</label>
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
          {/* Document List */}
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

          {/* Split Editor */}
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
