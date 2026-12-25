import { useEffect, useState } from "react";
import { Download, FileBarChart2 } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";

function downloadCsv(filename, rows) {
  if (!rows.length) return;
  const headers = Object.keys(rows[0]);
  const csv = [
    headers.join(","),
    ...rows.map((row) =>
       headers
         .map((h) => `"${String(row[h] ?? "").replaceAll('"', '""')}"`)
         .join(",")
    ),
  ].join("\n");

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

export default function Reports() {
  const { isDemo } = useDemoMode();
  const [evaluations, setEvaluations] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);

    useEffect(() => {
      setLoading(true);
      Promise.all([
         endpoints.evaluations({ is_demo: isDemo }),
         endpoints.incidents({ is_demo: isDemo }),
      ])
         .then(([evRes, incRes]) => {
            setEvaluations(evRes.data || []);
            setIncidents(incRes.data || []);
         })
         .finally(() => setLoading(false));
    }, [isDemo]);

    const exportEvaluations = () => {
       downloadCsv(
          `agentscope-evaluations-${isDemo ? "demo" : "live"}.csv`,
          evaluations.map((e) => ({
            id: e.id,
            trace_id: e.trace_id,
            overall_score: e.overall_score,
            status: e.status,
            claim_status: e.claim_status,
            uncertainty_level: e.uncertainty_level,
            evaluator_engine: e.evaluator_engine,
            created_at: e.created_at,
          }))
       );
    };

    const exportIncidents = () => {
      downloadCsv(
        `agentscope-incidents-${isDemo ? "demo" : "live"}.csv`,
        incidents.map((i) => ({
          incident_code: i.incident_code,
          severity: i.severity,
          failure_category: i.failure_category,
          review_status: i.review_status,
           trace_id: i.trace_id,
           root_cause_explanation: i.root_cause_explanation,
         }))
      );
    };

    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-xl font-semibold text-white">Reports & Analytics</h1>
          <p className="text-sm text-slate-400">
             Export evaluation summaries and incident reports as CSV files.
          </p>
        </div>

         <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
           <div className="panel p-5 space-y-3">
             <div className="flex items-center gap-2 text-white font-medium">
               <FileBarChart2 className="w-4 h-4 text-violet-400" />
               Evaluations Report
             </div>
             <p className="text-xs text-slate-400">
               {loading ? "Loading..." : `${evaluations.length} evaluation record(s) ready for export.`}
             </p>
             <button
               type="button"
               onClick={exportEvaluations}
               disabled={!evaluations.length}
               className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-violet-600 hover:bg-violet-500 text-xs
             >
               <Download className="w-3.5 h-3.5" />
               Export Evaluations CSV
             </button>
           </div>

          <div className="panel p-5 space-y-3">
             <div className="flex items-center gap-2 text-white font-medium">
               <FileBarChart2 className="w-4 h-4 text-rose-400" />
               Incidents Report
             </div>
             <p className="text-xs text-slate-400">
               {loading ? "Loading..." : `${incidents.length} incident record(s) ready for export.`}
             </p>
             <button
               type="button"
               onClick={exportIncidents}
               disabled={!incidents.length}
               className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-xs fon
             >
               <Download className="w-3.5 h-3.5" />
               Export Incidents CSV
             </button>
          </div>
        </div>
      </div>
    );
}
