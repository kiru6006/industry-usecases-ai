import React from "react";

const SENSITIVITY_STYLES: Record<string, string> = {
  regulated: "bg-rose-50 text-rose-800 border-rose-200",
  confidential: "bg-amber-50 text-amber-800 border-amber-200",
  internal: "bg-sky-50 text-sky-800 border-sky-200",
  public: "bg-emerald-50 text-emerald-800 border-emerald-200",
};

const TIER_STYLES: Record<string, string> = {
  dossier: "bg-indigo-50 text-indigo-800 border-indigo-200",
  blueprint: "bg-violet-50 text-violet-800 border-violet-200",
  discovery: "bg-slate-100 text-slate-700 border-slate-200",
};

export const Badge: React.FC<{ label: string; className?: string }> = ({ label, className = "" }) => (
  <span
    className={`inline-flex items-center rounded border px-2 py-0.5 text-xs font-medium ${className}`}
  >
    {label}
  </span>
);

export const SensitivityBadge: React.FC<{ value: string }> = ({ value }) => (
  <Badge
    label={value}
    className={SENSITIVITY_STYLES[value] ?? "bg-slate-100 text-slate-700 border-slate-200"}
  />
);

export const TierBadge: React.FC<{ value: string }> = ({ value }) => (
  <Badge
    label={value}
    className={TIER_STYLES[value] ?? "bg-slate-100 text-slate-700 border-slate-200"}
  />
);
