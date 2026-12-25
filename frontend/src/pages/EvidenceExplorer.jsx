import { useEffect, useState } from "react";
import { FileSearch } from "lucide-react";
import { endpoints } from "../services/endpoints";

export default function EvidenceExplorer() {
  const [items, setItems] = useState([]);
  const [filters, setFilters] = useState({
    finding_status: "",
    conflicting_only: false,
    missing_only: false,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

    useEffect(() => {
      setLoading(true);
      setError("");
      endpoints
        .evidence({
           finding_status: filters.finding_status || undefined,
           conflicting_only: filters.conflicting_only || undefined,
           missing_only: filters.missing_only || undefined,
        })
        .then((res) => setItems(res.data || []))
        .catch((err) => setError(err.message))
        .finally(() => setLoading(false));
    }, [filters]);

    return (
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
             <h1 className="text-xl font-semibold text-white">Evidence Explorer</h1>
    <p className="text-sm text-slate-400">
      Audit confirmed, likely, and unverifiable evidence backing every evaluation.
    </p>
  </div>

  <div className="flex flex-wrap items-center gap-3 text-xs">
    <select
      value={filters.finding_status}
      onChange={(e) => setFilters({ ...filters, finding_status: e.target.value })}
      className="px-3 py-1.5 rounded-lg bg-[#0d1320] border border-slate-700 text-slate-200"
    >
      <option value="">All Findings</option>
      <option value="confirmed">Confirmed</option>
      <option value="likely">Likely</option>
      <option value="unverifiable">Unverifiable</option>
    </select>

    <label className="inline-flex items-center gap-1.5 text-slate-300">
      <input
         type="checkbox"
         checked={filters.conflicting_only}
         onChange={(e) => setFilters({ ...filters, conflicting_only: e.target.checked })}
      />
      Conflicting only
    </label>

    <label className="inline-flex items-center gap-1.5 text-slate-300">
       <input
          type="checkbox"
          checked={filters.missing_only}
          onChange={(e) => setFilters({ ...filters, missing_only: e.target.checked })}
       />
       Missing only
    </label>
  </div>
</div>

{error && (
   <div className="panel p-4 border-rose-500/40 text-rose-300 text-sm">{error}</div>
)}

{loading ? (
  <div className="panel p-8 text-sm text-slate-400">Loading evidence records...</div>
) : items.length === 0 ? (
  <div className="panel p-8 text-sm text-slate-400">No evidence records match these filters.</div>
) : (
  <div className="space-y-3">
    {items.map((ev) => (
      <div key={ev.id} className="panel p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
             <FileSearch className="w-4 h-4 text-blue-400" />
             <span className="text-sm font-semibold text-white">{ev.title}</span>
             <span className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                {ev.source_type}
             </span>
          </div>
          <div className="flex items-center gap-2 text-[11px]">
             {ev.is_conflicting && (
                <span className="px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-300">
                  Conflicting
                </span>
             )}
             {ev.is_missing && (
                <span className="px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-300">
                  Missing
                </span>
             )}
             <span
                className={`px-2 py-0.5 rounded-full uppercase ${
                  ev.finding_status === "confirmed"
                    ? "bg-emerald-500/15 text-emerald-300"
                    : ev.finding_status === "likely"
                    ? "bg-blue-500/15 text-blue-300"
                    : "bg-amber-500/15 text-amber-300"
                }`}
             >
                {ev.finding_status}
             </span>
                     </div>
                   </div>

                 <pre className="text-[11px] text-slate-300 bg-[#0b101b] border border-slate-800 rounded-lg p-3 overflo
                   {JSON.stringify(ev.payload, null, 2)}
                 </pre>
              </div>
            ))}
          </div>
        )}
      </div>
    );
}
