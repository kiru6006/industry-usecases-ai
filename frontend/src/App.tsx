import React from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AppShell } from "./layouts/AppShell";
import { HomePage } from "./features/home/HomePage";
import { IndustriesPage, IndustryDetailPage } from "./features/industries/IndustriesPage";
import { UseCasesPage } from "./features/use-cases/UseCasesPage";
import { UseCaseDetailPage } from "./features/use-cases/UseCaseDetailPage";
import { ComparePage } from "./features/use-cases/ComparePage";
import { StartPage } from "./features/start/StartPage";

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
          <Route path="/start" element={<StartPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </QueryClientProvider>
);

export default App;
