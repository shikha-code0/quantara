# Module Guide — QUANTARA

| Module | Folder | Main Files | Responsibility | Dependencies | Status |
|---|---|---|---|---|---|
| Config | `backend/app` | `config.py` | Loads `.env` safely and reports honest `active_execution_mode` | `pydantic-settings` | Complete |
| Database | `backend/app/database` | `connection.py`, `models.py`, `seed.py` | SQLite engine, ORM schema, real-engine sample seeding | `sqlalchemy` | Complete |
| Schemas | `backend/app/schemas` | `simulation.py` | Pydantic validation for all API payloads & outputs | `pydantic` | Complete |
| Virtual Office | `backend/app/simulation` | `virtual_office.py`, `task_templates.py` | Stateful Calendar, Email, Document Storage services & templates | stdlib | Complete |
| Chaos Engine | `backend/app/simulation` | `chaos_engine.py` | Deterministic disruption definitions & live injection | `virtual_office` | Complete |
| Dependency Graph | `backend/app/simulation` | `dependency_graph.py` | NetworkX DAG layout, root causes, downstream impact | `networkx` | Complete |
| Controller | `backend/app/simulation` | `controller.py` | Runs LangGraph workflows & persists results to SQLite | `langgraph`, `sqlalchemy` | Complete |
| Agents | `backend/app/agents` | `state.py`, `nodes.py`, `workflow.py`, `llm_provider.py`, `architecture.py` | 5-node LangGraph StateGraph & optional LLM wrapper | `langgraph`, `httpx` | Complete |
| Evaluation | `backend/app/evaluation` | `engine.py` | Transparent 40/25/15/10/10 weighted resilience scoring | stdlib | Complete |
| Services | `backend/app/services` | `arena_service.py`, `adaptive_service.py`, `report_service.py` | Paired Arena comparison, rule-based adaptation, MD reports | `controller`, `dependency_graph` | Complete |
| API Routers | `backend/app/api` | `overview.py`, `simulations.py`, `agents.py`, `analysis.py`, `arena.py`, `adaptive.py`, `reports.py` | REST endpoints consumed by the React frontend | `fastapi`, `services` | Complete |
| Frontend Core | `frontend/src` | `App.jsx`, `services/api.js`, `hooks/useSimulation.js`, `data/constants.js` | Routing, API client, live replay hook, constants | `react-router-dom` | Complete |
| UI Components | `frontend/src/components` | `Sidebar`, `TopNavbar`, `MetricCard`, `AgentCard`, `StatusBadge`, `ConfirmationDialog`, etc. | Reusable dark cyber-lab UI system | `lucide-react`, `recharts` | Complete |
| Pages | `frontend/src/pages` | All 8 dedicated pages (`Overview` through `Reports`) | Complete user workflows connected to FastAPI | `reactflow`, `recharts`, `api.js` | Complete |
| Tests | `backend/tests` | `test_quantara.py` | Deterministic unit & workflow tests | `pytest` | Complete |

## How to Test Each Layer
- **Simulation & Evaluation:** `cd backend; .\.venv\Scripts\pytest.exe -v`
- **REST API:** Visit `http://127.0.0.1:8000/docs` and execute `GET /api/overview` or `POST /api/simulations`.
- **Frontend UI:** Run `npm run dev` in `frontend/` and verify all 8 routes in browser.
