import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import MainLayout from "./layouts/MainLayout";
import OverviewPage from "./pages/OverviewPage";
import SimulationLabPage from "./pages/SimulationLabPage";
import AgentStudioPage from "./pages/AgentStudioPage";
import LiveSimulationPage from "./pages/LiveSimulationPage";
import FailureAnalysisPage from "./pages/FailureAnalysisPage";
import AgentArenaPage from "./pages/AgentArenaPage";
import AdaptiveIntelligencePage from "./pages/AdaptiveIntelligencePage";
import ReportsPage from "./pages/ReportsPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<OverviewPage />} />
          <Route path="/lab" element={<SimulationLabPage />} />
          <Route path="/agents" element={<AgentStudioPage />} />
          <Route path="/live" element={<LiveSimulationPage />} />
          <Route path="/analysis" element={<FailureAnalysisPage />} />
          <Route path="/arena" element={<AgentArenaPage />} />
          <Route path="/adaptive" element={<AdaptiveIntelligencePage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
