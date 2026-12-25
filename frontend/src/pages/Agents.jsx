import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bot, ChevronRight, Plus, X } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";
const INITIAL_FORM = {
  name: "",
  description: "",
  framework: "LangGraph",
  model_name: "gemini-2.0-flash",
  assigned_role: "",
  latency_threshold_ms: 2500,
  cost_threshold_usd: 0.02,
  version_tag: "v1.0.0",
};

export default function Agents() {
  const { isDemo } = useDemoMode();
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState(INITIAL_FORM);
  const [submitting, setSubmitting] = useState(false);

  const loadAgents = () => {
     setLoading(true);
     setError("");
     endpoints
       .agents({ is_demo: isDemo })
       .then((res) => setAgents(res.data || []))
       .catch((err) => setError(err.message))
       .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadAgents();
  }, [isDemo]);

  const handleSubmit = async (e) => {
     e.preventDefault();
     setSubmitting(true);
     setError("");
     try {
       await endpoints.createAgent({
         name: form.name,
         description: form.description,
         framework: form.framework,
         model_name: form.model_name,
         assigned_role: form.assigned_role,
         latency_threshold_ms: Number(form.latency_threshold_ms),
         cost_threshold_usd: Number(form.cost_threshold_usd),
         is_demo: isDemo,
         initial_version: {
            version_tag: form.version_tag || "v1.0.0",
            model_name: form.model_name,
            system_prompt: form.assigned_role,
            changelog: "Initial registration via AgentScope UI",
            is_active: true,
         },
       });
       setForm(INITIAL_FORM);
       setShowModal(false);
       loadAgents();
     } catch (err) {
       setError(err.message);
     } finally {
       setSubmitting(false);
     }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
           <h1 className="text-xl font-semibold text-white">Agent Management</h1>
           <p className="text-sm text-slate-400">
             Register external AI agents, inspect frameworks, and manage versions.
           </p>
        </div>
        <button
           type="button"
           onClick={() => setShowModal(true)}
      className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-violet-600 hover:bg-violet-500 text-sm f
  >
    <Plus className="w-4 h-4" />
    Register Agent
  </button>
</div>

{error && (
   <div className="panel p-4 border-rose-500/40 text-rose-300 text-sm">{error}</div>
)}

{loading ? (
  <div className="panel p-8 text-sm text-slate-400">Loading registered agents...</div>
) : agents.length === 0 ? (
  <div className="panel p-8 text-center text-sm text-slate-400">
    No agents found in this mode. Register an agent to begin monitoring traces.
  </div>
) : (
  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
    {agents.map((agent) => (
      <Link
         key={agent.id}
         to={`/agents/${agent.id}`}
         className="panel panel-hover p-5 flex flex-col justify-between gap-4"
      >
         <div>
           <div className="flex items-start justify-between gap-3">
             <div className="flex items-center gap-2.5">
                <div className="p-2 rounded-lg bg-violet-500/15 text-violet-300">
                  <Bot className="w-4 h-4" />
                </div>
                <div>
                  <h2 className="text-sm font-semibold text-white">{agent.name}</h2>
                  <div className="text-xs text-slate-400">
                    {agent.framework} · {agent.model_name}
                  </div>
                </div>
             </div>
             <span className="px-2 py-0.5 rounded-full text-[11px] bg-emerald-500/15 text-emerald-300 border bo
                {agent.status}
             </span>
           </div>
           <p className="text-xs text-slate-400 mt-3 line-clamp-2">
             {agent.description || agent.assigned_role}
           </p>
         </div>

         <div className="flex items-center justify-between pt-3 border-t border-slate-800/80 text-xs text-slate
           <span>
             {agent.versions?.length || 0} version(s) · SLA {agent.latency_threshold_ms}ms
           </span>
           <span className="inline-flex items-center gap-1 text-violet-300">
             Details <ChevronRight className="w-3.5 h-3.5" />
           </span>
         </div>
      </Link>
    ))}
  </div>
)}

{showModal && (
  <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
    <div className="panel w-full max-w-lg p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-white">Register New AI Agent</h2>
        <button
          type="button"
          onClick={() => setShowModal(false)}
          className="text-slate-400 hover:text-white"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

       <form onSubmit={handleSubmit} className="space-y-3">
         <div>
           <label className="block text-xs text-slate-400 mb-1">Agent Name</label>
           <input
             required
    value={form.name}
    onChange={(e) => setForm({ ...form, name: e.target.value })}
    className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
    placeholder="e.g., BillingGuard Bot"
  />
</div>

<div className="grid grid-cols-2 gap-3">
  <div>
    <label className="block text-xs text-slate-400 mb-1">Framework</label>
    <input
       required
       value={form.framework}
       onChange={(e) => setForm({ ...form, framework: e.target.value })}
       className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
    />
  </div>
  <div>
    <label className="block text-xs text-slate-400 mb-1">Model</label>
    <input
       required
       value={form.model_name}
       onChange={(e) => setForm({ ...form, model_name: e.target.value })}
       className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
    />
  </div>
</div>

<div>
  <label className="block text-xs text-slate-400 mb-1">Assigned Role & Policy</label>
  <textarea
     required
     rows={3}
     value={form.assigned_role}
     onChange={(e) => setForm({ ...form, assigned_role: e.target.value })}
     className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
     placeholder="Only confirm refunds when refund_api returns status=processed."
  />
</div>

<div className="grid grid-cols-3 gap-3">
  <div>
    <label className="block text-xs text-slate-400 mb-1">Initial Version</label>
    <input
       value={form.version_tag}
       onChange={(e) => setForm({ ...form, version_tag: e.target.value })}
       className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
    />
  </div>
  <div>
    <label className="block text-xs text-slate-400 mb-1">Latency SLA (ms)</label>
    <input
       type="number"
       min={100}
       value={form.latency_threshold_ms}
       onChange={(e) => setForm({ ...form, latency_threshold_ms: e.target.value })}
       className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
    />
  </div>
  <div>
    <label className="block text-xs text-slate-400 mb-1">Cost Budget ($)</label>
    <input
       type="number"
       step="0.001"
       min={0}
       value={form.cost_threshold_usd}
       onChange={(e) => setForm({ ...form, cost_threshold_usd: e.target.value })}
       className="w-full px-3 py-2 rounded-lg bg-[#0b101b] border border-slate-700 text-sm text-white"
    />
  </div>
</div>

<div className="flex justify-end gap-2 pt-2">
  <button
    type="button"
    onClick={() => setShowModal(false)}
    className="px-4 py-2 rounded-lg text-sm text-slate-300 hover:bg-slate-800"
  >
    Cancel
                   </button>
                   <button
                     type="submit"
                     disabled={submitting}
                     className="px-4 py-2 rounded-lg bg-violet-600 hover:bg-violet-500 text-sm font-medium text-white d
                   >
                     {submitting ? "Registering..." : "Save Agent"}
                   </button>
                 </div>
              </form>
            </div>
          </div>
        )}
      </div>
    );
}
