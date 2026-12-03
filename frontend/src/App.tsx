import React from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AppShell } from "./layouts/AppShell";
import { HomePage } from "./features/home/HomePage";
import { IndustriesPage, IndustryDetailPage } from "./features/industries/IndustriesPage";
import { UseCasesPage } from "./features/use-cases/UseCasesPage";
import { UseCaseDetailPage } from "./features/use-cases/UseCaseDetailPage";
import { ComparePage } from "./features/use-cases/ComparePage";
import { FinderPage } from "./features/finder/FinderPage";
import { WorkspacePage } from "./features/workspace/WorkspacePage";
import { EvaluationPage, LearningPage } from "./features/evaluation/EvaluationAndLearningPages";
import { StartPage } from "./features/start/StartPage";
import {
  AdminReviewsPage,
  ArchitecturesPage,
  DatasetsPage,
  RepositoriesPage,
  TechnologiesPage,
} from "./features/ecosystem/EcosystemPages";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      retry: 1,
    },
  },
});

export const App: React.FC = () => (
  <QueryClientProvider client={queryClient}>
    <BrowserRouter>
      <Routes>
        <Route element={<AppShell />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/industries" element={<IndustriesPage />} />
          <Route path="/industries/:slug" element={<IndustryDetailPage />} />
          <Route path="/use-cases" element={<UseCasesPage />} />
          <Route path="/use-cases/compare" element={<ComparePage />} />
          <Route path="/use-cases/:id" element={<UseCaseDetailPage />} />
          <Route path="/finder" element={<FinderPage />} />
          <Route path="/technologies" element={<TechnologiesPage />} />
          <Route path="/architectures" element={<ArchitecturesPage />} />
          <Route path="/repositories" element={<RepositoriesPage />} />
          <Route path="/datasets" element={<DatasetsPage />} />
          <Route path="/workspace" element={<WorkspacePage />} />
          <Route path="/evaluation" element={<EvaluationPage />} />
          <Route path="/learning" element={<LearningPage />} />
          <Route path="/admin" element={<AdminReviewsPage />} />
          <Route path="/start" element={<StartPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </QueryClientProvider>
);

export default App;
