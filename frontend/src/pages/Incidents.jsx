import { useEffect, useState } from "react";
import { AlertTriangle } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";

export default function Incidents() {
  const { isDemo } = useDemoMode();
  const [incidents, setIncidents] = useState([]);
  const [filters, setFilters] = useState({ severity: "", review_status: "" });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

    const loadIncidents = () => {
      setLoading(true);
      setError("");
      endpoints
     .incidents({
        is_demo: isDemo,
        severity: filters.severity || undefined,
        review_status: filters.review_status || undefined,
     })
     .then((res) => setIncidents(res.data || []))
     .catch((err) => setError(err.message))
     .finally(() => setLoading(false));
};

useEffect(() => {
  loadIncidents();
}, [isDemo, filters.severity, filters.review_status]);

const handleStatusChange = async (id, reviewStatus) => {
   try {
     await endpoints.patchIncident(id, { review_status: reviewStatus });
     setIncidents((prev) =>
        prev.map((inc) => (inc.id === id ? { ...inc, review_status: reviewStatus } : inc))
     );
   } catch (err) {
     setError(err.message);
   }
};

return (
  <div className="space-y-6">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div>
         <h1 className="text-xl font-semibold text-white">Failure & Incident Management</h1>
         <p className="text-sm text-slate-400">
           Triage false success claims, tool failures, hallucinations, and SLA breaches.
         </p>
      </div>

       <div className="flex items-center gap-2">
         <select
           value={filters.severity}
           onChange={(e) => setFilters({ ...filters, severity: e.target.value })}
           className="px-3 py-1.5 rounded-lg bg-[#0d1320] border border-slate-700 text-xs text-slate-200"
         >
           <option value="">All Severities</option>
           <option value="critical">Critical</option>
           <option value="high">High</option>
           <option value="medium">Medium</option>
           <option value="low">Low</option>
         </select>

         <select
            value={filters.review_status}
            onChange={(e) => setFilters({ ...filters, review_status: e.target.value })}
            className="px-3 py-1.5 rounded-lg bg-[#0d1320] border border-slate-700 text-xs text-slate-200"
         >
            <option value="">All Review States</option>
            <option value="open">Open</option>
            <option value="investigating">Investigating</option>
            <option value="resolved">Resolved</option>
            <option value="dismissed">Dismissed</option>
         </select>
       </div>
     </div>

     {error && (
        <div className="panel p-4 border-rose-500/40 text-rose-300 text-sm">{error}</div>
     )}

     {loading ? (
       <div className="panel p-8 text-sm text-slate-400">Loading incidents...</div>
     ) : incidents.length === 0 ? (
       <div className="panel p-8 text-sm text-slate-400">No incidents match these filters.</div>
     ) : (
       <div className="space-y-3">
         {incidents.map((inc) => (
           <div key={inc.id} className="panel p-5 space-y-3">
             <div className="flex flex-wrap items-center justify-between gap-3">
               <div className="flex items-center gap-2.5">
                  <AlertTriangle className="w-4 h-4 text-rose-400" />
                  <span className="text-sm font-semibold text-white">{inc.incident_code}</span>
                  <span
                        className={`text-[11px] px-2 py-0.5 rounded-full uppercase ${
                          inc.severity === "critical"
                            ? "bg-rose-500/20 text-rose-300 border border-rose-500/40"
                            : inc.severity === "high"
                            ? "bg-amber-500/20 text-amber-300"
                            : "bg-blue-500/20 text-blue-300"
                        }`}
                    >
                      {inc.severity}
                    </span>
                    <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                      {inc.failure_category}
                    </span>
                  </div>

                  <select
                    value={inc.review_status}
                    onChange={(e) => handleStatusChange(inc.id, e.target.value)}
                    className="px-2.5 py-1 rounded-md bg-[#0b101b] border border-slate-700 text-xs text-slate-200"
                  >
                    <option value="open">Open</option>
                    <option value="investigating">Investigating</option>
                    <option value="resolved">Resolved</option>
                    <option value="dismissed">Dismissed</option>
                  </select>
                </div>

                 <div className="text-sm text-slate-300">{inc.root_cause_explanation}</div>
                 <div className="text-xs text-violet-300 bg-violet-500/10 border border-violet-500/20 rounded-lg p-3">
                   Recommended Action: {inc.recommended_action}
                 </div>
                 <div className="text-[11px] text-slate-500">
                   Related Trace: {inc.trace_id}
                 </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
}
