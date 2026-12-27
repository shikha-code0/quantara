# QUANTARA — Quantitative AI Evaluation

**Tagline:** *Measure Intelligence. Test Resilience. Evaluate Recovery.*

QUANTARA is a simulation-based AI agent evaluation platform that tests how reliably autonomous multi-agent workflows perform long-running tasks when unexpected failures, unavailable tools, missing documents, and conflicting instructions occur.

> **Core Principle:** QUANTARA does not simply test whether an AI agent can complete a task. It quantitatively evaluates how reliably that agent performs when things go wrong.

## Key Capabilities

- **8 Dedicated Pages:** Overview, Simulation Lab, Agent Studio, Live Simulation, Failure Analysis, Agent Arena, Adaptive Intelligence, and Reports.
- **Stateful Virtual Office:** Simulated Calendar, Document Storage, and Email services with invariant checking.
- **Chaos Injection Engine:** Calendar outage, missing document, conflicting instructions, email failure, and participant unavailable.
- **LangGraph Orchestration:** Real 5-node `StateGraph` (`planner` → `executor` → `monitor` → `recovery` → `evaluator`) with loop limits and conditional transitions.
- **NetworkX Failure Analysis:** DAG traversal computing root causes, critical paths, and blocked downstream tasks rendered interactively with React Flow.
- **Transparent Evaluation Engine:** Weighted 0–100 Resilience Score derived strictly from real execution logs and environment state.
- **Honest Execution Modes:** Supports OpenAI/Gemini via `backend/.env`. When no API key is configured, runs and explicitly labels `deterministic_engine` mode.

## Quick Start

### 1. Backend (FastAPI + SQLite + LangGraph)

```powershell
cd backend
.\.venv\Scripts\activate
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

API docs available at `http://127.0.0.1:8000/docs`.

### 2. Frontend (React + Vite + Tailwind CSS)

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`.

### 3. Run Automated Backend Tests

```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

## Documentation Index

See `/docs` for full architecture, module guide, API reference, database schema, LangGraph workflow, testing guide, and beginner interview preparation.
