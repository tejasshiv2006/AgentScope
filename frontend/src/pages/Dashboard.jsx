import { useEffect, useState } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AlertCircle, CheckCircle2, Clock, Coins, Cpu, ShieldAlert } from "lucide-react";
import { endpoints } from "../services/endpoints";
import { useDemoMode } from "../context/DemoModeContext";

function KpiCard({ label, value, sub, icon: Icon, accent = "text-violet-400" }) {
  return (
     <div className="panel panel-hover p-4">
       <div className="flex items-center justify-between mb-2">
         <span className="text-xs text-slate-400">{label}</span>
         <Icon className={`w-4 h-4 ${accent}`} />
       </div>
       <div className="text-2xl font-semibold text-white">{value}</div>
       {sub && <div className="text-xs text-slate-400 mt-1">{sub}</div>}
     </div>
  );
}

export default function Dashboard() {
  const { isDemo } = useDemoMode();
  const [data, setData] = useState(null);
  const [trends, setTrends] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

    useEffect(() => {
      let active = true;
      setLoading(true);
      setError("");

      Promise.all([
         endpoints.dashboard(isDemo),
         endpoints.trends({ is_demo: isDemo }),
      ])
         .then(([dashRes, trendRes]) => {
            if (!active) return;
            setData(dashRes.data);
            setTrends(trendRes.data?.points || []);
         })
         .catch((err) => {
            if (!active) return;
            setError(err.message);
         })
         .finally(() => active && setLoading(false));

      return () => {
         active = false;
      };
    }, [isDemo]);

    if (loading) {
      return <div className="panel p-8 text-sm text-slate-400">Loading reliability telemetry...</div>;
    }

    if (error) {
      return (
      <div className="panel p-6 border-rose-500/40 text-rose-300 text-sm">
        Failed to load dashboard: {error}
      </div>
    );
}

const kpis = data?.kpis || {};

return (
  <div className="space-y-6">
    <div>
      <h1 className="text-xl font-semibold text-white">Reliability Overview</h1>
      <p className="text-sm text-slate-400">
         Hybrid deterministic + Gemini evaluation across monitored customer-support agents.
      </p>
    </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
           label="Overall Reliability"
           value={`${kpis.overall_reliability_score ?? 0}%`}
           sub={`${kpis.total_agents ?? 0} agents monitored`}
           icon={CheckCircle2}
           accent="text-emerald-400"
        />
        <KpiCard
           label="Success Rate"
           value={`${kpis.success_rate_pct ?? 0}%`}
           sub={`${kpis.total_sessions ?? 0} sessions · ${kpis.failed_interactions ?? 0} failed`}
           icon={ShieldAlert}
           accent="text-blue-400"
        />
        <KpiCard
           label="Avg Latency"
           value={`${kpis.avg_latency_ms ?? 0} ms`}
           sub={`${(kpis.total_tokens ?? 0).toLocaleString()} total tokens`}
           icon={Clock}
           accent="text-violet-400"
        />
        <KpiCard
           label="Estimated API Cost"
           value={`$${Number(kpis.estimated_cost_usd ?? 0).toFixed(4)}`}
           sub={`${kpis.total_traces ?? 0} traces evaluated`}
           icon={Coins}
           accent="text-amber-400"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="panel p-5 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-medium text-slate-200">Reliability Score Trend</h2>
            <Cpu className="w-4 h-4 text-violet-400" />
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends}>
                <defs>
                   <linearGradient id="relGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.45} />
                      <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0} />
                   </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="label" stroke="#64748b" fontSize={12} />
                <YAxis domain={[0, 100]} stroke="#64748b" fontSize={12} />
                <Tooltip
                   contentStyle={{
                      backgroundColor: "#0f172a",
                      borderColor: "#334155",
                      borderRadius: "8px",
                      fontSize: "12px",
                   }}
                />
                <Area
                   type="monotone"
                   dataKey="reliability_score"
                   stroke="#a78bfa"
                   fill="url(#relGrad)"
              strokeWidth={2}
           />
         </AreaChart>
      </ResponsiveContainer>
    </div>
  </div>

  <div className="panel p-5">
    <h2 className="text-sm font-medium text-slate-200 mb-4">Failure Categories</h2>
    <div className="h-64">
       <ResponsiveContainer width="100%" height="100%">
         <BarChart data={data?.failure_distribution || []} layout="vertical">
           <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
           <XAxis type="number" stroke="#64748b" fontSize={11} />
           <YAxis
              dataKey="category"
              type="category"
              width={120}
              stroke="#94a3b8"
              fontSize={11}
           />
           <Tooltip
              contentStyle={{
                 backgroundColor: "#0f172a",
                 borderColor: "#334155",
                 borderRadius: "8px",
                 fontSize: "12px",
              }}
           />
           <Bar dataKey="count" fill="#3b82f6" radius={[0, 4, 4, 0]} />
         </BarChart>
       </ResponsiveContainer>
    </div>
  </div>
</div>

<div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
  <div className="panel p-5">
    <h2 className="text-sm font-medium text-slate-200 mb-3">Recent Incidents</h2>
    <div className="space-y-2.5">
      {(data?.recent_incidents || []).length === 0 ? (
         <div className="text-xs text-slate-400">No incidents recorded in this scope.</div>
      ) : (
         data.recent_incidents.map((inc) => (
           <div
             key={inc.id}
             className="p-3 rounded-lg bg-[#0b101b] border border-slate-800/80 flex items-start justify-between
           >
             <div>
                <div className="flex items-center gap-2">
                  <AlertCircle className="w-3.5 h-3.5 text-rose-400" />
                  <span className="text-xs font-semibold text-white">{inc.incident_code}</span>
                  <span className="text-[11px] px-2 py-0.5 rounded bg-rose-500/15 text-rose-300">
                    {inc.failure_category}
                  </span>
                </div>
                <p className="text-xs text-slate-400 mt-1">{inc.root_cause_explanation}</p>
             </div>
             <span className="text-[11px] uppercase text-slate-400 shrink-0">
                {inc.review_status}
             </span>
           </div>
         ))
      )}
    </div>
  </div>

  <div className="panel p-5">
    <h2 className="text-sm font-medium text-slate-200 mb-3">Latest Evaluations</h2>
    <div className="space-y-2.5">
      {(data?.latest_evaluations || []).map((ev) => (
        <div
          key={ev.id}
          className="p-3 rounded-lg bg-[#0b101b] border border-slate-800/80 flex items-center justify-between"
        >
          <div>
             <div className="text-xs font-medium text-slate-200">
               Claim Status: <span className="text-violet-300">{ev.claim_status}</span>
             </div>
                     <div className="text-[11px] text-slate-400 mt-0.5">
                        Confidence: {ev.uncertainty_level} · Status: {ev.status}
                     </div>
                   </div>
                   <div className="text-sm font-semibold text-white">{ev.overall_score}%</div>
                 </div>
               ))}
             </div>
          </div>
        </div>
      </div>
    );
}

