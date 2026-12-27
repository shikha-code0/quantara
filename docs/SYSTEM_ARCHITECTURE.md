# System Architecture — QUANTARA

```mermaid
flowchart LR
    UI["React + Vite Frontend\n(Tailwind, Recharts, React Flow)"]
    API["FastAPI Backend\n(/api/* REST Routers)"]
    CTRL["SimulationController"]
    ENV["VirtualOfficeEnv\n(Calendar, Docs, Email)"]
    CHAOS["ChaosEngine"]
    LG["LangGraph StateGraph\n(Planner/Executor/Monitor/Recovery/Evaluator)"]
    NX["NetworkX DAG Analyzer"]
    EVAL["Quantitative Evaluation Engine"]
    DB["SQLite via SQLAlchemy"]

    UI <-->|JSON REST via /api proxy| API
    API --> CTRL
    API --> NX
    CTRL --> ENV
    CTRL --> CHAOS
    CTRL --> LG
    LG --> ENV
    LG --> EVAL
    CTRL --> DB
    API --> DB
```

## Layer Separation

1. **Presentation Layer (`frontend/src`)**: Eight dedicated pages sharing a single layout shell (`Sidebar`, `TopNavbar`) and centralized `services/api.js`.
2. **API Layer (`backend/app/api`)**: Thin FastAPI routers validating inputs with Pydantic and delegating work to controllers/services.
3. **Orchestration Layer (`backend/app/agents`)**: LangGraph `StateGraph` coordinating five modular nodes with safety step limits and retry budgets.
4. **Simulation Layer (`backend/app/simulation`)**: Stateful `VirtualOfficeEnv`, `ChaosEngine`, `task_templates`, and NetworkX `dependency_graph`.
5. **Evaluation & Analytics Layer (`backend/app/evaluation`, `backend/app/services`)**: Scoring formula, Agent Arena paired benchmarking, rule-based Adaptive Intelligence, and Report generation.
6. **Persistence Layer (`backend/app/database`)**: SQLAlchemy ORM models backed by SQLite (`backend/quantara.db`).

## Request Flow Example (`Launch Simulation`)
1. User clicks **Launch Simulation** in `SimulationLabPage.jsx`.
2. `api.createSimulation(payload)` sends `POST /api/simulations`.
3. FastAPI validates payload with `CreateSimulationRequest`.
4. `SimulationController.execute_simulation()` builds `VirtualOfficeEnv`, `ChaosEngine`, and compiles the LangGraph workflow.
5. LangGraph runs `planner -> executor -> monitor (-> recovery) -> evaluator -> END`.
6. Controller persists `SimulationRun`, `ExecutionEvent`, and `ChaosInjection` rows to SQLite.
7. Frontend navigates to `/live?runId=<id>&autoplay=1` and replays actual persisted events.
