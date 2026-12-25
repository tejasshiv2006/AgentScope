
import api from "./api";

export const endpoints = {
  // Health Check
  health: () => api.get("/api/health"),

  // Dashboard
  dashboard: (isDemo) =>
    api.get("/api/analytics/dashboard", {
      params: { is_demo: isDemo },
    }),

  // Trends
  trends: (params) =>
    api.get("/api/analytics/trends", { params }),

  // Agents
  agents: (params) =>
    api.get("/api/agents", { params }),

  createAgent: (payload) =>
    api.post("/api/agents", payload),

  getAgent: (id) =>
    api.get(`/api/agents/${id}`),

  compareAgents: (params) =>
    api.get("/api/agents/compare", { params }),

  // Sessions
  sessions: (params) =>
    api.get("/api/sessions", { params }),

  createSession: (payload) =>
    api.post("/api/sessions", payload),

  // Traces
  traces: (params) =>
    api.get("/api/traces", { params }),

  getTrace: (id) =>
    api.get(`/api/traces/${id}`),

  ingestTrace: (payload) =>
    api.post("/api/traces/ingest", payload),

  // Evaluations
  evaluations: (params) =>
    api.get("/api/evaluations", { params }),

  runEvaluation: (payload) =>
    api.post("/api/evaluations/run", payload),

  // Incidents
  incidents: (params) =>
    api.get("/api/incidents", { params }),

  patchIncident: (id, payload) =>
    api.patch(`/api/incidents/${id}`, payload),

  // Recommendations
  recommendations: (params) =>
    api.get("/api/recommendations", { params }),

  patchRecommendation: (id, payload) =>
    api.patch(`/api/recommendations/${id}`, payload),

  // Evidence
  evidence: (params) =>
    api.get("/api/evidence", { params }),
};
