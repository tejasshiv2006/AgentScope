import { NavLink, Outlet } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  Bot,
  FileBarChart2,
  FileSearch,
  GitCompare,
  LayoutDashboard,
  Lightbulb,
  ShieldCheck,
} from "lucide-react";
import { useDemoMode } from "../context/DemoModeContext";

const navItems = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/agents", label: "Agent Management", icon: Bot },
  { to: "/traces", label: "Trace Explorer", icon: Activity },
  { to: "/evaluations", label: "Evaluation Studio", icon: ShieldCheck },
  { to: "/incidents", label: "Incidents", icon: AlertTriangle },
  { to: "/evidence", label: "Evidence Explorer", icon: FileSearch },
  { to: "/compare", label: "Version Compare", icon: GitCompare },
  { to: "/recommendations", label: "Recommendations", icon: Lightbulb },
  { to: "/reports", label: "Reports & CSV", icon: FileBarChart2 },
];

export default function AppLayout() {
  const { isDemo, setIsDemo } = useDemoMode();

  return (
    <div className="min-h-screen flex bg-[#090d16] text-slate-100">
      <aside className="w-64 shrink-0 border-r border-slate-800/80 bg-[#0d1320] flex flex-col justify-between p-4">
        <div>
           <div className="flex items-center gap-2.5 px-2 py-2 mb-6">
             <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-violet-500 to-blue-500 flex items-center justi
               AS
             </div>
             <div>
               <div className="font-semibold text-sm tracking-tight">AgentScope</div>
               <div className="text-[11px] text-slate-400">Reliability Observability</div>
             </div>
           </div>

          <nav className="space-y-1">
            {navItems.map(({ to, label, icon: Icon }) => (
               <NavLink
                 key={to}
                 to={to}
                 end={to === "/"}
                 className={({ isActive }) =>
                   `flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm transition-colors ${
                      isActive
                        ? "bg-violet-500/15 text-violet-300 border border-violet-500/30"
                        : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/50"
                   }`
                 }
               >
                 <Icon className="w-4 h-4 shrink-0" />
                 <span>{label}</span>
               </NavLink>
            ))}
          </nav>
        </div>

        <div className="panel p-3 mt-6">
          <div className="flex items-center justify-between gap-2">
            <div>
               <div className="text-xs font-medium text-slate-200">Demo Mode</div>
               <div className="text-[11px] text-slate-400">
                 {isDemo ? "Showing seeded data" : "Live prod traces"}
               </div>
            </div>
            <button
               type="button"
               onClick={() => setIsDemo((v) => !v)}
               className={`px-2.5 py-1 rounded-md text-xs font-medium border transition ${
                 isDemo
                   ? "bg-violet-500/20 text-violet-300 border-violet-500/40"
                   : "bg-slate-800 text-slate-300 border-slate-700"
               }`}
            >
               {isDemo ? "ON" : "OFF"}
            </button>
          </div>
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-slate-800/80 bg-[#0c121f]/80 backdrop-blur px-6 flex items-center ju
          <div className="flex items-center gap-3">
            <span className="text-xs uppercase tracking-wider text-slate-400">
               AI Agent Reliability Platform
            </span>
            {isDemo && (
               <span className="px-2 py-0.5 text-[11px] rounded-full bg-amber-500/15 text-amber-300 border border-amb
                 Demo Dataset Active
               </span>
            )}
          </div>
          <div className="text-xs text-slate-400">Claim vs. Actual State Verification</div>
        </header>
          <main className="flex-1 p-6 max-w-[1440px] w-full mx-auto">
             <Outlet />
          </main>
        </div>
      </div>
    );
}