Import and wire these three pages:

import EvaluationStudio from "./pages/EvaluationStudio";
import Incidents from "./pages/Incidents";
import EvidenceExplorer from "./pages/EvidenceExplorer";

// Inside <Route element={<AppLayout />}>:
<Route path="/evaluations" element={<EvaluationStudio />} />
<Route path="/incidents" element={<Incidents />} />
<Route path="/evidence" element={<EvidenceExplorer />} />


