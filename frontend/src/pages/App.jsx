Import Agents, AgentDetails, and TraceExplorer, and replace those routes inside <Routes>:

import Agents from "./pages/Agents";
import AgentDetails from "./pages/AgentDetails";
import TraceExplorer from "./pages/TraceExplorer";

// Inside <Route element={<AppLayout />}>:
<Route path="/agents" element={<Agents />} />
<Route path="/agents/:id" element={<AgentDetails />} />
<Route path="/traces" element={<TraceExplorer />} />

