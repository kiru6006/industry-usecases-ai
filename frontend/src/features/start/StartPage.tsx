import React from "react";
import { Link } from "react-router-dom";

const STEPS = [
  "1. Job — Name actor, trigger, frequency, and observable done_when.",
  "2. Boundary — Define in_scope and out_of_scope (include stakeholder wish-list items).",
  "3. Reads, Writes, Human Gates — Empty writes means a draft-only product. Every write requires a human gate.",
  "4. Topology — Pick one primary pattern; add roles only when checking a distinct failure mode.",
  "5. Data — Name a concrete synthetic or committable demo_dataset before writing prompts.",
  "6. Prompt Allow & Forbid — Explicitly forbid credentials, secrets, and unnecessary regulated IDs.",
  "7. Refusals — Write at least three user requests the agent must decline.",
  "8. Evaluation — 8 to 12 golden cases, >=2 metrics (grounding + task), baseline, and failure_that_blocks_demo.",
  "9. Week-One Slice — Cut to one user, one source, one decision, and one runnable command.",
];

export const StartPage: React.FC = () => (
  <div className="space-y-6 max-w-3xl">
    <section className="rounded-lg border border-slate-200 bg-white p-6 space-y-3">
      <h1 className="text-xl font-semibold text-slate-900">30-Minute Engineer Start Guide</h1>
      <p className="text-sm text-slate-600">
        Follow this exact sequence before writing prompts or choosing a vector store. Skipping ahead
        produces a tool-calling chatbot with no evaluation bar.
      </p>
      <ol className="space-y-2 text-sm text-slate-800 pt-2">
        {STEPS.map((s) => (
          <li key={s} className="rounded border border-slate-100 bg-slate-50 px-3 py-2">
            {s}
          </li>
        ))}
      </ol>
      <div className="pt-3 flex gap-2">
        <Link
          to="/industries"
          className="rounded-md bg-indigo-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-indigo-700"
        >
          Pick an Industry & Sector
        </Link>
        <Link
          to="/use-cases"
          className="rounded-md border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
        >
          Study Ready Dossiers
        </Link>
      </div>
    </section>
  </div>
);
