import { useEffect, useState } from "react";
import { Activity, Play, Wrench } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";

export default function TraceExplorer() {
  const { isDemo } = useDemoMode();
  const [agents, setAgents] = useState([]);
  const [traces, setTraces] = useState([]);
  const [selected, setSelected] = useState(null);
  const [filters, setFilters] = useState({ agent_id: "", status: "" });
  const [loading, setLoading] = useState(true);
  const [runningEval, setRunningEval] = useState(false);
  const [feedback, setFeedback] = useState("");

    const loadData = () => {
       setLoading(true);
       Promise.all([
          endpoints.agents({ is_demo: isDemo }),
          endpoints.traces({
             is_demo: isDemo,
             agent_id: filters.agent_id || undefined,
             status: filters.status || undefined,
          }),
       ])
          .then(([agentsRes, tracesRes]) => {
             setAgents(agentsRes.data || []);
             const list = tracesRes.data || [];
             setTraces(list);
             setSelected((prev) => list.find((t) => t.id === prev?.id) || list[0] || null);
          })
          .finally(() => setLoading(false));
    };

    useEffect(() => {
      loadData();
    }, [isDemo, filters.agent_id, filters.status]);

    const handleRunEvaluation = async (traceId) => {
      setRunningEval(true);
      setFeedback("");
      try {
        const res = await endpoints.runEvaluation({ trace_id: traceId, use_llm: true });
        setFeedback(`Evaluation completed: score ${res.data.overall_score}% (${res.data.claim_status})`);
      } catch (err) {
        setFeedback(`Evaluation failed: ${err.message}`);
  } finally {
    setRunningEval(false);
  }
};

return (
  <div className="space-y-6">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div>
         <h1 className="text-xl font-semibold text-white">Trace Explorer</h1>
         <p className="text-sm text-slate-400">
           Inspect conversations, execution status, tool calls, latency, and token usage.
         </p>
      </div>

       <div className="flex items-center gap-2">
         <select
           value={filters.agent_id}
           onChange={(e) => setFilters({ ...filters, agent_id: e.target.value })}
           className="px-3 py-1.5 rounded-lg bg-[#0d1320] border border-slate-700 text-xs text-slate-200"
         >
           <option value="">All Agents</option>
           {agents.map((a) => (
             <option key={a.id} value={a.id}>{a.name}</option>
           ))}
         </select>

         <select
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            className="px-3 py-1.5 rounded-lg bg-[#0d1320] border border-slate-700 text-xs text-slate-200"
         >
            <option value="">All Statuses</option>
            <option value="success">Success</option>
            <option value="failed">Failed</option>
            <option value="partial">Partial</option>
            <option value="timeout">Timeout</option>
         </select>
       </div>
     </div>

     {feedback && (
        <div className="panel p-3 text-xs text-violet-300 border-violet-500/40">{feedback}</div>
     )}

     {loading ? (
       <div className="panel p-8 text-sm text-slate-400">Loading traces...</div>
     ) : traces.length === 0 ? (
       <div className="panel p-8 text-sm text-slate-400">No traces match the selected filters.</div>
     ) : (
       <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
         <div className="panel p-3 lg:col-span-2 space-y-2 max-h-[640px] overflow-y-auto">
           {traces.map((t) => (
             <button
               key={t.id}
               type="button"
               onClick={() => setSelected(t)}
               className={`w-full text-left p-3 rounded-lg border transition ${
                  selected?.id === t.id
                    ? "bg-violet-500/15 border-violet-500/40"
                    : "bg-[#0b101b] border-slate-800/80 hover:border-slate-700"
               }`}
             >
               <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold text-white">
                    {t.external_trace_id || t.id.slice(0, 8)}
                  </span>
                  <span
                    className={`text-[10px] px-2 py-0.5 rounded-full uppercase ${
                      t.execution_status === "success"
                        ? "bg-emerald-500/15 text-emerald-300"
                        : t.execution_status === "failed"
                        ? "bg-rose-500/15 text-rose-300"
                        : "bg-amber-500/15 text-amber-300"
                    }`}
                  >
                    {t.execution_status}
                  </span>
               </div>
      <p className="text-xs text-slate-400 truncate mt-1">{t.user_input}</p>
      <div className="text-[11px] text-slate-500 mt-1.5">
        {t.total_latency_ms}ms · {t.total_tokens} tok · ${Number(t.estimated_cost_usd).toFixed(4)}
      </div>
    </button>
  ))}
</div>

<div className="panel p-5 lg:col-span-3 space-y-5">
  {selected && (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4">
        <div>
          <div className="flex items-center gap-2">
             <Activity className="w-4 h-4 text-violet-400" />
             <h2 className="text-sm font-semibold text-white">
               Trace {selected.external_trace_id || selected.id.slice(0, 8)}
             </h2>
          </div>
          <div className="text-xs text-slate-400 mt-1">
             Latency: {selected.total_latency_ms}ms · Retries: {selected.retry_count} · Cost: ${Number(sele
          </div>
        </div>
        <button
          type="button"
          disabled={runningEval}
          onClick={() => handleRunEvaluation(selected.id)}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-violet-600 hover:bg-violet
        >
          <Play className="w-3.5 h-3.5" />
          {runningEval ? "Evaluating..." : "Run Evaluation"}
        </button>
      </div>

      <div className="space-y-3">
        <div className="p-3.5 rounded-lg bg-[#0b101b] border border-slate-800">
          <div className="text-[11px] uppercase text-slate-400 mb-1">User Input</div>
          <p className="text-sm text-slate-200">{selected.user_input}</p>
        </div>
        <div className="p-3.5 rounded-lg bg-[#0b101b] border border-slate-800">
          <div className="text-[11px] uppercase text-violet-300 mb-1">Agent Response</div>
          <p className="text-sm text-slate-200">{selected.agent_response}</p>
        </div>
      </div>

      <div>
        <div className="flex items-center gap-2 text-xs font-medium text-slate-200 mb-2">
           <Wrench className="w-3.5 h-3.5 text-blue-400" />
           Tool Calls ({selected.tool_calls?.length || 0})
        </div>
        {(selected.tool_calls || []).length === 0 ? (
           <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/30 text-xs text-amber-200
             No tool calls recorded for this trace.
           </div>
        ) : (
           <div className="space-y-2.5">
             {selected.tool_calls.map((tc) => (
               <div key={tc.id} className="p-3 rounded-lg bg-[#0b101b] border border-slate-800 text-xs spac
                  <div className="flex items-center justify-between">
                     <span className="font-semibold text-white">{tc.tool_name}</span>
                     <span className={tc.status === "success" ? "text-emerald-400" : "text-rose-400"}>
                       {tc.status} · {tc.latency_ms}ms
                     </span>
                  </div>
                  {tc.expected_tool && tc.expected_tool !== tc.tool_name && (
                     <div className="text-amber-300">
                       Tool mismatch — expected: {tc.expected_tool}
                     </div>
                  )}
                  {tc.error_message && (
                     <div className="text-rose-300">{tc.error_message}</div>
                  )}
                  <pre className="text-[11px] text-slate-400 bg-black/30 p-2 rounded overflow-x-auto">
                     {JSON.stringify({ input: tc.input_payload, output: tc.output_payload }, null, 2)}
                  </pre>
               </div>
             ))}
           </div>
        )}
                   </div>
                 </>
              )}
            </div>
          </div>
        )}
      </div>
    );
}
