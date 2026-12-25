import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, GitCompare, Layers } from "lucide-react";
import { endpoints } from "../services/endpoints";

export default function AgentDetails() {
  const { id } = useParams();
  const [agent, setAgent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

    useEffect(() => {
      setLoading(true);
      endpoints
        .getAgent(id)
        .then((res) => setAgent(res.data))
        .catch((err) => setError(err.message))
        .finally(() => setLoading(false));
    }, [id]);

    if (loading) return <div className="panel p-8 text-sm text-slate-400">Loading agent details...</div>;
    if (error) return <div className="panel p-6 border-rose-500/40 text-rose-300 text-sm">{error}</div>;
    if (!agent) return null;

    return (
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
             <Link to="/agents" className="inline-flex items-center gap-1 text-xs text-violet-300 hover:underline mb-2"
               <ArrowLeft className="w-3.5 h-3.5" /> Back to Agents
             </Link>
             <h1 className="text-xl font-semibold text-white">{agent.name}</h1>
             <p className="text-sm text-slate-400">{agent.framework} · {agent.model_name}</p>
          </div>
          <Link
             to="/compare"
             className="inline-flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-700 hover:border-violet
          >
             <GitCompare className="w-4 h-4 text-violet-400" />
             Compare Versions
          </Link>
        </div>

         <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
           <div className="panel p-4">
             <div className="text-xs text-slate-400">Status</div>
             <div className="text-lg font-semibold text-emerald-400 mt-1 capitalize">{agent.status}</div>
           </div>
           <div className="panel p-4">
             <div className="text-xs text-slate-400">Latency Threshold</div>
             <div className="text-lg font-semibold text-white mt-1">{agent.latency_threshold_ms} ms</div>
           </div>
           <div className="panel p-4">
             <div className="text-xs text-slate-400">Cost Budget / Trace</div>
             <div className="text-lg font-semibold text-white mt-1">${Number(agent.cost_threshold_usd).toFixed(4)}</div
           </div>
         </div>
         <div className="panel p-5">
           <h2 className="text-sm font-medium text-slate-200 mb-2">Assigned Role & Guardrails</h2>
           <p className="text-sm text-slate-400 leading-relaxed">{agent.assigned_role}</p>
         </div>

        <div className="panel p-5">
          <div className="flex items-center gap-2 mb-4">
             <Layers className="w-4 h-4 text-violet-400" />
             <h2 className="text-sm font-medium text-slate-200">Registered Versions</h2>
          </div>
          <div className="space-y-3">
             {(agent.versions || []).map((v) => (
               <div key={v.id} className="p-4 rounded-lg bg-[#0b101b] border border-slate-800/80">
                 <div className="flex items-center justify-between">
                   <span className="text-sm font-semibold text-white">{v.version_tag}</span>
                   <span className={`text-[11px] px-2 py-0.5 rounded-full ${v.is_active ? "bg-emerald-500/15 text-emera
                      {v.is_active ? "Active" : "Archived"}
                   </span>
                 </div>
                 <div className="text-xs text-slate-400 mt-1">Model: {v.model_name}</div>
                 {v.changelog && <div className="text-xs text-slate-300 mt-2">{v.changelog}</div>}
               </div>
             ))}
          </div>
        </div>
      </div>
    );
}
