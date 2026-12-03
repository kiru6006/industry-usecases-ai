import React, { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  BookOpen,
  Building2,
  Compass,
  Cpu,
  Database,
  FolderKanban,
  FlaskConical,
  GitBranch,
  GitCompare,
  GraduationCap,
  Home,
  Layers,
  Menu,
  Network,
  Search,
  ShieldCheck,
  X,
} from "lucide-react";
import { api } from "../services/api";

const NAV_ITEMS = [
  { to: "/", label: "Home", icon: Home, end: true },
  { to: "/industries", label: "Industries", icon: Building2 },
  { to: "/use-cases", label: "Use Cases", icon: Layers },
  { to: "/use-cases/compare", label: "Compare", icon: GitCompare },
  { to: "/finder", label: "AI Finder", icon: Compass },
  { to: "/technologies", label: "Technologies", icon: Cpu },
  { to: "/architectures", label: "Architectures", icon: Network },
  { to: "/repositories", label: "GitHub Repos", icon: GitBranch },
  { to: "/datasets", label: "Datasets", icon: Database },
  { to: "/workspace", label: "Workspace", icon: FolderKanban },
  { to: "/evaluation", label: "Evaluation Lab", icon: FlaskConical },
  { to: "/learning", label: "Learning Paths", icon: GraduationCap },
  { to: "/admin", label: "Admin Queue", icon: ShieldCheck },
  { to: "/start", label: "Engineer Start", icon: BookOpen },
];

export const AppShell: React.FC = () => {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [queryText, setQueryText] = useState("");
  const navigate = useNavigate();

  const { data: health } = useQuery({
    queryKey: ["health"],
    queryFn: api.health,
    staleTime: 60_000,
  });

  const { data: searchData, isFetching } = useQuery({
    queryKey: ["search", queryText],
    queryFn: () => api.search(queryText),
    enabled: searchOpen && queryText.trim().length >= 2,
  });

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((prev) => !prev);
      } else if (e.key === "Escape") {
        setSearchOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const handleSelectHit = (entityType: string, entityId: string) => {
    setSearchOpen(false);
    setQueryText("");
    if (entityType === "use_case") navigate(`/use-cases/${entityId}`);
    else if (entityType === "industry") navigate(`/industries/${entityId}`);
    else navigate(`/industries`);
  };

  return (
    <div className="min-h-screen flex bg-slate-50 text-slate-900">
      {/* Desktop Sidebar */}
      <aside className="hidden md:flex md:w-60 md:flex-col border-r border-slate-200 bg-white">
        <div className="h-14 flex items-center gap-2 px-4 border-b border-slate-200">
          <Compass className="h-5 w-5 text-indigo-600" />
          <Link to="/" className="font-semibold text-sm tracking-tight text-slate-900">
            Industry Agent Studio
          </Link>
        </div>
        <nav className="flex-1 p-3 space-y-1" aria-label="Main navigation">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-indigo-50 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`
              }
            >
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </nav>
        {health && (
          <div className="p-3 border-t border-slate-200 text-xs text-slate-500 space-y-0.5">
            <div className="font-medium text-slate-700">
              {health.database_dialect.toUpperCase()} · LLM: {health.llm_provider}
            </div>
            <div>
              {health.industries_count} industries · {health.sectors_count} sectors ·{" "}
              {health.use_cases_count} dossiers
            </div>
          </div>
        )}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex md:hidden">
          <div className="fixed inset-0 bg-slate-900/40" onClick={() => setMobileOpen(false)} />
          <div className="relative z-50 flex w-64 flex-col bg-white border-r border-slate-200">
            <div className="h-14 flex items-center justify-between px-4 border-b border-slate-200">
              <span className="font-semibold text-sm">Industry Agent Studio</span>
              <button
                type="button"
                aria-label="Close navigation"
                onClick={() => setMobileOpen(false)}
                className="p-1 rounded hover:bg-slate-100"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <nav className="p-3 space-y-1">
              {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
                <NavLink
                  key={to}
                  to={to}
                  end={end}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium ${
                      isActive ? "bg-indigo-50 text-indigo-700" : "text-slate-700 hover:bg-slate-100"
                    }`
                  }
                >
                  <Icon className="h-4 w-4" />
                  {label}
                </NavLink>
              ))}
            </nav>
          </div>
        </div>
      )}

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-slate-200 bg-white px-4 flex items-center justify-between gap-4 sticky top-0 z-20">
          <div className="flex items-center gap-3">
            <button
              type="button"
              aria-label="Open navigation"
              onClick={() => setMobileOpen(true)}
              className="md:hidden p-1.5 rounded hover:bg-slate-100"
            >
              <Menu className="h-5 w-5" />
            </button>
            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              className="flex items-center gap-2 w-64 sm:w-80 rounded-md border border-slate-200 bg-slate-50 px-3 py-1.5 text-sm text-slate-500 hover:border-slate-300"
            >
              <Search className="h-4 w-4" />
              <span className="flex-1 text-left">Search industries, sectors, dossiers...</span>
              <kbd className="hidden sm:inline rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[11px] font-mono text-slate-500">
                ⌘K
              </kbd>
            </button>
          </div>
          <div className="text-xs text-slate-500 hidden sm:block">
            Git-First Knowledge Lake · {health?.database_dialect === "static-snapshot" ? "GitHub Pages Demo" : "SQLite Live"}
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>

      {/* Global Search Modal */}
      {searchOpen && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-slate-900/40 pt-20 px-4"
          onClick={() => setSearchOpen(false)}
        >
          <div
            className="w-full max-w-2xl rounded-lg border border-slate-200 bg-white shadow-xl overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 border-b border-slate-200 px-3 py-2.5">
              <Search className="h-4 w-4 text-slate-400" />
              <input
                autoFocus
                type="text"
                value={queryText}
                onChange={(e) => setQueryText(e.target.value)}
                placeholder="Search by industry, trigger, pattern, medication, CVE..."
                className="flex-1 text-sm outline-none bg-transparent"
              />
              <button
                type="button"
                onClick={() => setSearchOpen(false)}
                className="text-xs text-slate-400 hover:text-slate-600"
              >
                ESC
              </button>
            </div>
            <div className="max-h-96 overflow-y-auto divide-y divide-slate-100">
              {queryText.trim().length < 2 && (
                <div className="p-4 text-xs text-slate-500">
                  Type at least 2 characters to search across SQLite FTS5 index.
                </div>
              )}
              {isFetching && <div className="p-4 text-xs text-slate-500">Searching...</div>}
              {searchData && searchData.results.length === 0 && (
                <div className="p-4 text-xs text-slate-500">No matches for "{queryText}".</div>
              )}
              {searchData?.results.map((hit) => (
                <button
                  key={`${hit.entity_type}-${hit.entity_id}`}
                  type="button"
                  onClick={() => handleSelectHit(hit.entity_type, hit.entity_id)}
                  className="w-full text-left px-4 py-3 hover:bg-slate-50 transition-colors"
                >
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-600">
                      {hit.entity_type.replace("_", " ")}
                    </span>
                    <span className="text-sm font-medium text-slate-900">{hit.title}</span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 line-clamp-2">{hit.summary}</p>
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
