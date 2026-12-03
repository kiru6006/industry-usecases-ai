# Frontend Architecture Specification — React 19 + TypeScript + Vite + Tailwind + shadcn/ui

> **Stack:** React 19, TypeScript 5.x (strict), Vite 6, Tailwind CSS 4, shadcn/ui (Radix UI), TanStack Query v5, Zustand v5, React Router v7, Mermaid, React Flow (`@xyflow/react`), Recharts, Vitest, Playwright, `axe-core`.
> **Parent Blueprint:** [docs/IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md)

---

## 1. Design Philosophy & UX Constraints

1. **Engineering-First Density**: Compact tables, structured tabs, breadcrumbs, deep-linkable URL filters, and side-by-side comparisons. No oversized decorative cards, vanity metric walls, or hidden navigation.
2. **Light-First Theme**: Clean, high-contrast light theme by default with optional dark mode persisted in `localStorage` and CSS custom properties (`shadcn/ui` tokens).
3. **Zero Paid API Key Experience**: Every discovery, filter, comparison, deterministic AI suitability assessment, feasibility calculation, and template-based specification export works with `LLM_PROVIDER=none`. Optional AI features display clear capability status and degrade gracefully.
4. **Accessibility Target**: WCAG 2.2 AA across desktop (`1440×900`), tablet (`768×1024`), and mobile (`390×844`) viewports; full keyboard navigation (`Cmd/Ctrl+K` global search, roving tabindex in tabs, focus traps in drawers/modals).
5. **Untrusted Markdown Safety**: All ingested or user-edited Markdown renders through `react-markdown` + `remark-gfm` + `rehype-sanitize` (strict allowlist; zero `dangerouslySetInnerHTML`).

---

## 2. Application Layout & Navigation Architecture

```mermaid
flowchart LR
    Sidebar["Collapsible Left Sidebar (Desktop) / Drawer (Mobile)"]
    TopBar["Top Bar: Breadcrumbs + Cmd+K Global Search + Theme Toggle"]
    Main["Main Content Viewport (Max-width Fluid Grid)"]
    Sidebar --> TopBar
    TopBar --> Main
```

### 2.1 Persistent Navigation Map (All 16 Modules)

| Group | Route | Module | Priority |
|---|---|---|---|
| **Discover** | `/` | Home & Global Search | P0 |
| | `/industries`, `/industries/:slug` | Industry Explorer (12-section view) | P0 |
| | `/processes` | Business Process & Function Explorer | P0 |
| | `/use-cases`, `/use-cases/:id`, `/use-cases/compare` | AI Use Case Library & Comparison | P0 |
| **Intelligence** | `/finder` | AI Opportunity Finder & Feasibility Calculator | P1 |
| | `/technologies`, `/algorithms/:slug` | AI Technology & Algorithm Explorer | P0 |
| | `/architectures`, `/architectures/:slug` | Architecture Pattern Library | P0 |
| **Resources** | `/repositories` | GitHub Repository Intelligence (L0–L4) | P0 |
| | `/datasets` | Dataset Explorer | P0 |
| | `/frameworks` | Framework & Tool Explorer | P0 |
| | `/research` | Research Library | P1 |
| **Build & Verify** | `/workspace`, `/workspace/:projectId` | Engineering Workspace (`DOC-01..DOC-14`) | P1 |
| | `/evaluation` | AI Evaluation & Testing Lab | P1 |
| | `/learning` | 8-Layer & Role-Based Learning Roadmaps | P1 |
| **Govern** | `/governance` | Security, Threat Model & Domain Rules | P1 |
| | `/admin` | Knowledge Administration & Review Queue | P0 |
| | `/start` | Engineer Start Guide (`ENGINEER-START.md`) | P0 |

---

## 3. Core Page Architectures

### 3.1 Homepage (`/`)
Answers 5 immediate questions without decorative bloat:
1. *What AI project can I build?* → Global Search + Quick-Filter Bar.
2. *Which industry should I explore?* → Compact Industry Strip (30 configurable industries from API, never hardcoded).
3. *Which business problem should I solve?* → Business Function pivot + link to AI Opportunity Finder.
4. *Which technology should I learn?* → 12 AI Technology category pills + Learning Roadmaps entry.
5. *How do I start developing?* → Featured `dossier`-tier blueprints + Beginner on-ramps + `/start` link.

### 3.2 Use-Case Detail Page (`/use-cases/:id`) — 12-Tab Structure
Header displays: `id`, `title`, Industry/Sector breadcrumb, **Completeness Tier badge** (`discovery | blueprint | dossier`), **Editorial Status** (`draft | review | ready`), **Verification Level** (`L0..L4`), **Sensitivity badge** (`public | internal | confidential | regulated`), **Provenance badge**, Bookmark button, Compare toggle, and Export (`Markdown | JSON`) dropdown.

| # | Tab | Primary Data Rendered |
|---|---|---|
| 1 | **Overview** | Summary, problem statement, actors (`primary`, `approver`), `done_when`, business impact, `related`/`supersedes`. |
| 2 | **Business Process** | Trigger, frequency, current workaround, root causes, stakeholders, system of record. |
| 3 | **AI Suitability** | `ai_assessment.necessity`, non-AI alternatives (rules/SQL/RPA/ML), feasibility breakdown. |
| 4 | **Data** | `systems_of_record`, `demo_dataset`, `prompt_allowed`, `prompt_forbidden`, `state` (`session`, `case`, `never_store`), linked datasets. |
| 5 | **Architecture** | Primary pattern (`patterns[0]`), interactive React Flow / Mermaid topology diagram, roles & handoff, stack (`week_one` vs `production_direction`, `counterparty`). |
| 6 | **Models** | Technologies, algorithms, model selection trade-offs, recommended frameworks. |
| 7 | **Workflow** | Step-by-step operational flow, deterministic business rules, decision gates. |
| 8 | **Build Guide** | `week_one` slice (`user`, `source`, `decision`, `deliverable`, `non_goals`), prerequisites, step-by-step build instructions, "Open in Engineering Workspace" CTA. |
| 9 | **Evaluation** | Golden set spec, metrics table (`name`, `definition`, `demo_bar`), baseline comparison, highlighted **`failure_that_blocks_demo`** alert banner. |
| 10 | **Security** | `boundary` (`in_scope`, `out_of_scope`, `reads`, `writes`, `human_gates`), `controls` (`refusals`, `audit`, `regulations`), applicable industry domain safety rules. |
| 11 | **Resources** | Verified GitHub repos (with L0–L4 badges & `use` guidance), datasets, research papers. |
| 12 | **Roadmap** | Development phases, learning outcomes, future enhancements, version history (`use_case_versions`). |

### 3.3 Engineering Workspace (`/workspace/:projectId`)
- Left rail: 14 document slots (`DOC-01`..`DOC-14`) + Tasks tab + Export Kit (`ZIP`, `CLAUDE.md`, `AGENTS.md`, `metadata.yaml`).
- Main pane: Split-view Markdown editor + live sanitized preview, diff banner when optional LLM enrichment is requested, explicit `ai_generated` vs `human_edited` badge per document.

---

## 4. State Management & Data Fetching Architecture

| State Category | Tool | Pattern |
|---|---|---|
| **Server / Catalog State** | TanStack Query v5 | Query keys `['use-cases', filters]`, `staleTime: 5m` for compiled catalog, ETag conditional requests, optimistic updates for bookmarks/tasks. |
| **URL / Filter State** | React Router `useSearchParams` | All explorer filters, sort, pagination, and active tab (`?tab=security`) live in URL for shareable deep links. |
| **Client UI State** | Zustand v5 | Sidebar collapsed state, theme, comparison tray (`selectedUseCaseIds[]`, max 4), unsaved workspace draft dirty flags. |
| **Streaming AI Responses** | Native `fetch` + `ReadableStream` (SSE) | `AbortController` cancellation on unmount or user Stop click; incremental token buffer; zero UI lockup. |
| **API Client Typing** | `openapi-typescript` | Generated directly from FastAPI `/openapi.json` into `src/types/api.generated.ts`; zero hand-maintained duplicate DTOs. |

---

## 5. Directory Structure (`frontend/`)

```text
frontend/
├── index.html
├── package.json
├── tsconfig.json                   # strict: true, noUncheckedIndexedAccess: true
├── vite.config.ts                  # /api proxy -> http://127.0.0.1:8000
├── playwright.config.ts
└── src/
    ├── main.tsx
    ├── app/
    │   ├── router.tsx              # Lazy-loaded feature routes
    │   ├── providers.tsx           # QueryClientProvider, ThemeProvider, TooltipProvider
    │   └── error-boundary.tsx
    ├── components/
    │   ├── ui/                     # shadcn/ui primitives (Button, Tabs, Table, Dialog, Badge, Command...)
    │   ├── shared/                 # ProvenanceBadge, SensitivityBadge, TierBadge, FilterBar, DataTable
    │   ├── diagrams/               # MermaidRenderer (lazy), TopologyFlow (React Flow)
    │   └── search/                 # GlobalCommandSearch (Cmd+K)
    ├── layouts/
    │   ├── AppShell.tsx            # Desktop sidebar + mobile drawer + topbar + breadcrumbs
    │   └── PageHeader.tsx
    ├── features/                   # 16 domain slices (home, industries, processes, use-cases, finder,
    │                               # technologies, architectures, repositories, datasets, frameworks,
    │                               # research, workspace, evaluation, learning, governance, admin)
    ├── services/
    │   ├── api-client.ts           # Fetch wrapper + RFC 7807 error parser + SSE stream helper
    │   └── queries/                # TanStack Query hooks per domain
    ├── stores/
    │   └── ui-store.ts             # Zustand store (sidebar, compare tray, theme)
    ├── types/
    │   └── api.generated.ts        # Auto-generated from FastAPI OpenAPI 3.1
    └── tests/
        ├── unit/                   # Vitest + React Testing Library
        └── e2e/                    # Playwright + @axe-core/playwright
```

---

## 6. Performance & Quality Standards

- **Bundle Splitting**: Route-level `React.lazy()` + dynamic imports for heavy visualization libs (`mermaid`, `@xyflow/react`, `recharts`) so initial shell JS stays compact (<200 KB gzipped).
- **Virtualization**: `@tanstack/react-virtual` for tables exceeding 100 rows (500+ discovery entries, repositories, datasets).
- **Testing Gates**:
  - `npm run typecheck` (`tsc --noEmit`) — 0 errors.
  - `npm run lint` (ESLint + Prettier) — 0 warnings on CI.
  - `npm run test` (Vitest) — unit tests for filter serialization, feasibility visualization, comparison tray, badge rendering, Markdown sanitization.
  - `npm run test:e2e` (Playwright) — critical journeys on desktop & mobile + `axe-core` WCAG 2.2 AA check (0 critical/serious violations).
