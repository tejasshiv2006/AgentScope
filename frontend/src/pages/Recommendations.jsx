import { useEffect, useState } from "react";
import { Lightbulb } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";

export default function Recommendations() {
  const { isDemo } = useDemoMode();
  const [recs, setRecs] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

    useEffect(() => {
      setLoading(true);
      setError("");
      endpoints
        .recommendations({
          is_demo: isDemo,
          status: statusFilter || undefined,
    })
    .then((res) => setRecs(res.data || []))
    .catch((err) => setError(err.message))
    .finally(() => setLoading(false));
}, [isDemo, statusFilter]);

const handleStatusChange = async (id, nextStatus) => {
   try {
     await endpoints.patchRecommendation(id, { status: nextStatus });
     setRecs((prev) =>
        prev.map((r) => (r.id === id ? { ...r, status: nextStatus } : r))
     );
   } catch (err) {
     setError(err.message);
   }
};

return (
  <div className="space-y-6">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div>
         <h1 className="text-xl font-semibold text-white">Recommendations</h1>
         <p className="text-sm text-slate-400">
           Actionable remediation steps derived from evaluation findings and incidents.
         </p>
      </div>

      <select
        value={statusFilter}
        onChange={(e) => setStatusFilter(e.target.value)}
        className="px-3 py-1.5 rounded-lg bg-[#0d1320] border border-slate-700 text-xs text-slate-200"
      >
        <option value="">All Statuses</option>
        <option value="pending">Pending</option>
        <option value="accepted">Accepted</option>
        <option value="resolved">Resolved</option>
      </select>
    </div>

    {error && (
       <div className="panel p-4 border-rose-500/40 text-rose-300 text-sm">{error}</div>
    )}

    {loading ? (
      <div className="panel p-8 text-sm text-slate-400">Loading recommendations...</div>
    ) : recs.length === 0 ? (
      <div className="panel p-8 text-sm text-slate-400">No recommendations found.</div>
    ) : (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {recs.map((rec) => (
          <div key={rec.id} className="panel p-5 flex flex-col justify-between gap-4">
            <div className="space-y-2">
              <div className="flex items-center justify-between gap-2">
                 <div className="flex items-center gap-2">
                   <Lightbulb className="w-4 h-4 text-amber-400" />
                   <span className="text-sm font-semibold text-white">{rec.title}</span>
                 </div>
                 <span className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 uppercase">
                   {rec.priority}
                 </span>
              </div>
              <div className="text-xs text-violet-300">{rec.category}</div>
              <p className="text-xs text-slate-400 leading-relaxed">{rec.description}</p>
            </div>

            <div className="flex items-center justify-between pt-3 border-t border-slate-800/80 text-xs">
              <span className="text-slate-400 capitalize">Current: {rec.status}</span>
              <select
                 value={rec.status}
                 onChange={(e) => handleStatusChange(rec.id, e.target.value)}
                 className="px-2.5 py-1 rounded-md bg-[#0b101b] border border-slate-700 text-slate-200"
              >
                 <option value="pending">Pending</option>
                 <option value="accepted">Accepted</option>
                 <option value="resolved">Resolved</option>
              </select>
            </div>
          </div>
        ))}
           </div>
        )}
      </div>
    );
}
