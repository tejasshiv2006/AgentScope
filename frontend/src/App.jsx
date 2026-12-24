import { BrowserRouter, Route, Routes } from "react-router-dom";
import { DemoModeProvider } from "./context/DemoModeContext";
import AppLayout from "./layouts/AppLayout";
import Dashboard from "./pages/Dashboard";

function PlaceholderPage({ title, description }) {
  return (
     <div className="panel p-6">
       <h1 className="text-lg font-semibold text-white">{title}</h1>
       <p className="text-sm text-slate-400 mt-1">{description}</p>
     </div>
  );
}

export default function App() {
  return (
     <DemoModeProvider>
       <BrowserRouter>
         <Routes>
           <Route element={<AppLayout />}>
             <Route path="/" element={<Dashboard />} />
             <Route path="/agents" element={<PlaceholderPage title="Agent Management" description="Register agents, i
             <Route path="/traces" element={<PlaceholderPage title="Trace Explorer" description="Filter sessions, con
             <Route path="/evaluations" element={<PlaceholderPage title="Evaluation Studio" description="Inspect 6-di
             <Route path="/incidents" element={<PlaceholderPage title="Failure & Incident Management" description="Tr
             <Route path="/evidence" element={<PlaceholderPage title="Evidence Explorer" description="Audit confirmed
             <Route path="/compare" element={<PlaceholderPage title="Version Comparison" description="Compare reliabi
             <Route path="/recommendations" element={<PlaceholderPage title="Recommendations" description="Track pend
             <Route path="/reports" element={<PlaceholderPage title="Reports & Analytics" description="Export reliabi
           </Route>
         </Routes>
       </BrowserRouter>
     </DemoModeProvider>
  );
}
