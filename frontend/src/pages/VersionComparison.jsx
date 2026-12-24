import { useEffect, useState } from "react";
import { GitCompare } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";

export default function VersionComparison() {
  const { isDemo } = useDemoMode();
  const [agents, setAgents] = useState([]);
  const [agentId, setAgentId] = useState("");
  const [versionA, setVersionA] = useState("");
  const [versionB, setVersionB] = useState("");
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

    useEffect(() => {
      endpoints.agents({ is_demo: isDemo }).then((res) => {
        const list = res.data || [];
        setAgents(list);
        if (list.length > 0) {
          const first = list[0];
          setAgentId(first.id);
          const tags = (first.versions || []).map((v) => v.version_tag);
          setVersionA(tags[0] || "");
          setVersionB(tags[1] || tags[0] || "");
        }
      });
    }, [isDemo]);

    const selectedAgent = agents.find((a) => a.id === agentId);
    const versionTags = (selectedAgent?.versions || []).map((v) => v.version_tag);

    const handleCompare = async (e) => {
      e.preventDefault();
      if (!agentId || !versionA || !versionB) return;
      setLoading(true);
      setError("");
  try {
    const res = await endpoints.compareAgents({
      agent_id: agentId,
      version_a: versionA,
      version_b: versionB,
    });
    setComparison(res.data);
  } catch (err) {
    setError(err.message);
  } finally {
    setLoading(false);
  }
};

return (
  <div className="space-y-6">
    <div>
      <h1 className="text-xl font-semibold text-white">Version Comparison</h1>
      <p className="text-sm text-slate-400">
         Compare reliability scores, failure rates, latency, and cost across two versions of an agent.
      </p>
    </div>

     <form onSubmit={handleCompare} className="panel p-4 flex flex-wrap items-end gap-3">
       <div className="flex-1 min-w-[180px]">
         <label className="block text-xs text-slate-400 mb-1">Agent</label>
         <select
           value={agentId}
           onChange={(e) => {
              const nextId = e.target.value;
              setAgentId(nextId);
              const found = agents.find((a) => a.id === nextId);
              const tags = (found?.versions || []).map((v) => v.version_tag);
              setVersionA(tags[0] || "");
              setVersionB(tags[1] || tags[0] || "");
           }}
           className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
         >
           {agents.map((a) => (
              <option key={a.id} value={a.id}>{a.name}</option>
           ))}
         </select>
       </div>

      <div className="min-w-[130px]">
        <label className="block text-xs text-slate-400 mb-1">Baseline (A)</label>
        <select
          value={versionA}
          onChange={(e) => setVersionA(e.target.value)}
          className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
        >
          {versionTags.map((t) => (
             <option key={t} value={t}>{t}</option>
          ))}
        </select>
      </div>

      <div className="min-w-[130px]">
        <label className="block text-xs text-slate-400 mb-1">Candidate (B)</label>
        <select
          value={versionB}
          onChange={(e) => setVersionB(e.target.value)}
          className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
        >
          {versionTags.map((t) => (
             <option key={t} value={t}>{t}</option>
          ))}
        </select>
      </div>

       <button
         type="submit"
         disabled={loading}
         className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-violet-600 hover:bg-violet-500 text-sm f
       >
         <GitCompare className="w-4 h-4" />
         {loading ? "Comparing..." : "Compare"}
       </button>
     </form>
         {error && (
            <div className="panel p-4 border-rose-500/40 text-rose-300 text-sm">{error}</div>
         )}

         {comparison && (
           <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
             {[comparison.version_a, comparison.version_b].map((ver, idx) => (
               <div key={ver.version_tag} className="panel p-5 space-y-3">
                 <div className="text-xs uppercase text-violet-300">
                   {idx === 0 ? "Baseline" : "Candidate"} · {ver.version_tag}
                 </div>
                 <div className="text-2xl font-semibold text-white">{ver.reliability_score}%</div>
                 <div className="text-xs text-slate-400 space-y-1">
                   <div>Traces: {ver.trace_count}</div>
                   <div>Failure rate: {ver.failure_rate_pct}%</div>
                   <div>Avg latency: {ver.avg_latency_ms} ms</div>
                   <div>Avg cost: ${Number(ver.avg_cost_usd).toFixed(5)}</div>
                 </div>
               </div>
             ))}

             <div className="panel p-5 space-y-3 border-violet-500/30">
               <div className="text-xs uppercase text-blue-300">Deltas (B - A)</div>
               <div className="text-sm text-slate-200 space-y-1.5">
                  <div>
                    Reliability:{" "}
                    <span className={comparison.deltas.reliability_score >= 0 ? "text-emerald-400" : "text-rose-400"}>
                      {comparison.deltas.reliability_score >= 0 ? "+" : ""}
                      {comparison.deltas.reliability_score}%
                    </span>
                  </div>
                  <div>
                    Failure Rate:{" "}
                    <span className={comparison.deltas.failure_rate_pct <= 0 ? "text-emerald-400" : "text-rose-400"}>
                      {comparison.deltas.failure_rate_pct >= 0 ? "+" : ""}
                      {comparison.deltas.failure_rate_pct}%
                    </span>
                  </div>
                  <div>
                    Avg Latency:{" "}
                    <span className={comparison.deltas.avg_latency_ms <= 0 ? "text-emerald-400" : "text-rose-400"}>
                      {comparison.deltas.avg_latency_ms} ms
                    </span>
                  </div>
                  <div>
                    Avg Cost: ${Number(comparison.deltas.avg_cost_usd).toFixed(5)}
                  </div>
               </div>
             </div>
           </div>
        )}
      </div>
    );
}
