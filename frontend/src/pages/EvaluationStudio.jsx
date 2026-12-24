import { useEffect, useState } from "react";
import { ShieldCheck } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";

const DIMENSION_LABELS = {
  outcome_correctness: "Outcome Correctness & Task Completion",
  execution_tool_usage: "Execution & Tool Usage",
  role_adherence: "Role Adherence & Instruction Following",
  communication_quality: "Communication Quality",
  latency_response_time: "Latency & Response Time",
  cost_token_consumption: "Cost & Token Consumption",
};

function scoreColor(score) {
  if (score >= 80) return "bg-emerald-500";
  if (score >= 50) return "bg-amber-500";
  return "bg-rose-500";
}

export default function EvaluationStudio() {
  const { isDemo } = useDemoMode();
  const [evaluations, setEvaluations] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

    useEffect(() => {
      setLoading(true);
      setError("");
      endpoints
        .evaluations({ is_demo: isDemo })
    .then((res) => {
       const list = res.data || [];
       setEvaluations(list);
       setSelected(list[0] || null);
    })
    .catch((err) => setError(err.message))
    .finally(() => setLoading(false));
}, [isDemo]);

return (
  <div className="space-y-6">
    <div>
      <h1 className="text-xl font-semibold text-white">Evaluation Studio</h1>
      <p className="text-sm text-slate-400">
         Six-dimension hybrid evaluation with claim-versus-actual-state verification and uncertainty indicators.
      </p>
    </div>

    {error && (
       <div className="panel p-4 border-rose-500/40 text-rose-300 text-sm">{error}</div>
    )}

    {loading ? (
      <div className="panel p-8 text-sm text-slate-400">Loading evaluations...</div>
    ) : evaluations.length === 0 ? (
      <div className="panel p-8 text-sm text-slate-400">
        No evaluations found. Run an evaluation from the Trace Explorer.
      </div>
    ) : (
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <div className="panel p-3 lg:col-span-2 space-y-2 max-h-[640px] overflow-y-auto">
          {evaluations.map((ev) => (
             <button
               key={ev.id}
               type="button"
               onClick={() => setSelected(ev)}
               className={`w-full text-left p-3 rounded-lg border transition ${
                 selected?.id === ev.id
                   ? "bg-violet-500/15 border-violet-500/40"
                   : "bg-[#0b101b] border-slate-800/80 hover:border-slate-700"
               }`}
             >
               <div className="flex items-center justify-between">
                 <span className="text-xs font-semibold text-white">
                   Score: {Number(ev.overall_score).toFixed(1)}%
                 </span>
                 <span
                   className={`text-[10px] px-2 py-0.5 rounded-full uppercase ${
                      ev.status === "passed"
                        ? "bg-emerald-500/15 text-emerald-300"
                        : ev.status === "warning"
                        ? "bg-amber-500/15 text-amber-300"
                        : "bg-rose-500/15 text-rose-300"
                   }`}
                 >
                   {ev.status}
                 </span>
               </div>
               <div className="text-[11px] text-violet-300 mt-1">
                 Claim: {ev.claim_status}
               </div>
               <div className="text-[11px] text-slate-400 mt-0.5">
                 Confidence: {ev.uncertainty_level} · {ev.evaluator_engine}
               </div>
             </button>
          ))}
        </div>

        <div className="panel p-5 lg:col-span-3 space-y-5">
          {selected && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4">
                <div className="flex items-center gap-2.5">
                  <ShieldCheck className="w-5 h-5 text-violet-400" />
                  <div>
                    <h2 className="text-base font-semibold text-white">
                      Overall Reliability: {Number(selected.overall_score).toFixed(1)}%
                    </h2>
                    <div className="text-xs text-slate-400">
                           Engine: {selected.evaluator_engine} · Trace {selected.trace_id.slice(0, 8)}
                         </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-1 rounded-md text-xs bg-violet-500/15 text-violet-300 border border-v
                         {selected.claim_status}
                      </span>
                      <span className="px-2.5 py-1 rounded-md text-xs bg-slate-800 text-slate-300">
                         {selected.uncertainty_level}
                      </span>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-lg bg-[#0b101b] border border-slate-800 text-sm text-slate-300">
                    {selected.summary_explanation}
                  </div>

                  <div className="space-y-3">
                    <h3 className="text-xs font-medium uppercase tracking-wider text-slate-400">
                      Dimension Breakdown
                    </h3>
                    {(selected.scores || []).map((dim) => (
                      <div
                         key={dim.id}
                         className="p-3.5 rounded-lg bg-[#0b101b] border border-slate-800/80 space-y-2"
                      >
                         <div className="flex items-center justify-between text-xs">
                           <span className="font-medium text-slate-200">
                              {DIMENSION_LABELS[dim.dimension] || dim.dimension}
                           </span>
                           <div className="flex items-center gap-2">
                              <span className="text-[11px] text-slate-400 capitalize">
                                {dim.confidence}
                              </span>
                              <span className="font-semibold text-white">
                                {Number(dim.score).toFixed(0)}%
                              </span>
                           </div>
                         </div>
                         <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
                           <div
                              className={`h-full rounded-full ${scoreColor(Number(dim.score))}`}
                              style={{ width: `${Math.min(100, Math.max(0, Number(dim.score)))}%` }}
                           />
                         </div>
                         <p className="text-xs text-slate-400">{dim.explanation}</p>
                      </div>
                    ))}
                  </div>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    );
}
