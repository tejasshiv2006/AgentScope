Import and wire these three pages:

import EvaluationStudio from "./pages/EvaluationStudio";
import Incidents from "./pages/Incidents";
import EvidenceExplorer from "./pages/EvidenceExplorer";

// Inside <Route element={<AppLayout />}>:
<Route path="/evaluations" element={<EvaluationStudio />} />
<Route path="/incidents" element={<Incidents />} />
<Route path="/evidence" element={<EvidenceExplorer />} />

import { BrowserRouter, Route, Routes } from "react-router-dom";
import { DemoModeProvider } from "./context/DemoModeContext";
import AppLayout from "./layouts/AppLayout";
import Dashboard from "./pages/Dashboard";
import Agents from "./pages/Agents";
import AgentDetails from "./pages/AgentDetails";
import TraceExplorer from "./pages/TraceExplorer";
import EvaluationStudio from "./pages/EvaluationStudio";
import Incidents from "./pages/Incidents";
import EvidenceExplorer from "./pages/EvidenceExplorer";
import VersionComparison from "./pages/VersionComparison";
import Recommendations from "./pages/Recommendations";
import Reports from "./pages/Reports";

export default function App() {
  return (
    <DemoModeProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<AppLayout />}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/agents" element={<Agents />} />
              <Route path="/agents/:id" element={<AgentDetails />} />
              <Route path="/traces" element={<TraceExplorer />} />
              <Route path="/evaluations" element={<EvaluationStudio />} />
              <Route path="/incidents" element={<Incidents />} />
              <Route path="/evidence" element={<EvidenceExplorer />} />
              <Route path="/compare" element={<VersionComparison />} />
              <Route path="/recommendations" element={<Recommendations />} />
              <Route path="/reports" element={<Reports />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </DemoModeProvider>
    );
}


