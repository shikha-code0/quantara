const rawBase = (import.meta.env.VITE_API_BASE_URL || "").trim().replace(/\/$/, "");
const API_BASE = rawBase ? `${rawBase}/api` : "/api";

async function request(path, options = {}) {
  const config = {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  };

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, config);
  } catch (networkErr) {
    throw new Error(
      "Cannot reach the QUANTARA backend API. Verify the FastAPI server is running and CORS/API URL settings are correct."
    );
  }

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      detail = body.detail || body.message || detail;
    } catch {
      // ignore non-JSON body
    }
    throw new Error(detail);
  }

  const contentType = response.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) {
    throw new Error(
      `Expected JSON from the QUANTARA API (${API_BASE}${path}) but received "${contentType || "unknown"}". Check that VITE_API_BASE_URL points to your running FastAPI backend.`
    );
  }
  return response.json();
}

export const api = {
  getHealth: () => request("/health"),
  getOverview: () => request("/overview"),

  // Simulations
  getTemplates: () => request("/simulations/templates"),
  resetEnvironment: () => request("/simulations/reset", { method: "POST" }),
  listSimulations: () => request("/simulations"),
  getSimulation: (id) => request(`/simulations/${id}`),
  createSimulation: (payload) =>
    request("/simulations", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  injectChaos: (runId, eventType, severity = null) =>
    request(`/simulations/${runId}/inject`, {
      method: "POST",
      body: JSON.stringify({ event_type: eventType, severity }),
    }),
  deleteSimulation: (runId) => request(`/simulations/${runId}`, { method: "DELETE" }),

  // Agents
  getAgentArchitecture: () => request("/agents/architecture"),

  // Failure Analysis
  getLatestFailureAnalysis: () => request("/analysis/failures"),
  getFailureAnalysis: (runId) => request(`/analysis/failures/${runId}`),

  // Agent Arena
  listComparisons: () => request("/arena/comparisons"),
  compareAgents: (payload) =>
    request("/arena/compare", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Adaptive Intelligence
  getAdaptiveInsights: () => request("/adaptive/insights"),
  generateAdaptiveScenario: () => request("/adaptive/generate", { method: "POST" }),
  executeAdaptiveScenario: (recommendationId) =>
    request("/adaptive/execute", {
      method: "POST",
      body: JSON.stringify({ recommendation_id: recommendationId }),
    }),

  // Reports
  listReports: () => request("/reports"),
  getReport: (reportId) => request(`/reports/${reportId}`),
  generateReport: (runId, comparisonId = null) => {
    const query = comparisonId ? `?comparison_id=${encodeURIComponent(comparisonId)}` : "";
    return request(`/reports/generate/${runId}${query}`, { method: "POST" });
  },
  exportReportUrl: (reportId) => `${API_BASE}/reports/${reportId}/export`,
};
