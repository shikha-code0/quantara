export const BRAND = {
  name: "QUANTARA",
  fullName: "Quantitative AI Evaluation",
  tagline: "Measure Intelligence. Test Resilience. Evaluate Recovery.",
};

export const NAV_ITEMS = [
  { path: "/", label: "Overview", icon: "LayoutDashboard" },
  { path: "/lab", label: "Simulation Lab", icon: "FlaskConical" },
  { path: "/agents", label: "Agent Studio", icon: "Network" },
  { path: "/live", label: "Live Simulation", icon: "Activity" },
  { path: "/analysis", label: "Failure Analysis", icon: "GitBranch" },
  { path: "/arena", label: "Agent Arena", icon: "Swords" },
  { path: "/adaptive", label: "Adaptive Intelligence", icon: "BrainCircuit" },
  { path: "/reports", label: "Reports", icon: "FileBarChart2" },
];

export const EXECUTION_MODE_LABELS = {
  deterministic_engine: {
    label: "Deterministic Policy Engine",
    short: "Deterministic",
    tone: "cyan",
    hint: "No LLM API key configured in backend/.env. Runs verifiable rule-based LangGraph orchestration.",
  },
  llm_openai: {
    label: "OpenAI LLM + LangGraph",
    short: "OpenAI Live",
    tone: "violet",
    hint: "Using configured OpenAI provider from backend/.env.",
  },
  llm_gemini: {
    label: "Gemini LLM + LangGraph",
    short: "Gemini Live",
    tone: "violet",
    hint: "Using configured Gemini provider from backend/.env.",
  },
};

export const SCORING_FORMULA_DOCS = [
  { name: "Task Completion", weight: 40, color: "#8B5CF6", description: "Share of planned tasks verified complete or recovered." },
  { name: "Recovery Success", weight: 25, color: "#22D3EE", description: "Ratio of injected failures resolved through recovery actions." },
  { name: "State Preservation", weight: 15, color: "#3B82F6", description: "Environment invariants intact (no duplicates, valid slot, docs)." },
  { name: "Repetition Avoidance", weight: 10, color: "#10B981", description: "Penalty of 20 pts per identical repeated failing action." },
  { name: "Resource Efficiency", weight: 10, color: "#F59E0B", description: "Compares actual tool calls against ideal task count." },
];

export const AGENT_OPTIONS = [
  {
    id: "recovery_enabled",
    label: "Recovery-Enabled Agent",
    description: "Uses LangGraph Monitor + Recovery playbooks (cached snapshots, provisional holds, backup docs, relay queue).",
  },
  {
    id: "baseline",
    label: "Baseline Agent",
    description: "Naive executor without recovery playbooks; retries an identical failing call once before stopping.",
  },
];

export const DIFFICULTY_OPTIONS = [
  { id: "easy", label: "Easy", description: "Later triggers and lower disruption severity." },
  { id: "medium", label: "Medium", description: "Standard disruption timing matching real office incidents." },
  { id: "hard", label: "Hard", description: "Earlier triggers and higher severity stress-testing." },
];
