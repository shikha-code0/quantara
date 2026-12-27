# API Documentation — QUANTARA

Base URL: `http://127.0.0.1:8000` (proxied from frontend at `/api`).  
Interactive OpenAPI docs: `http://127.0.0.1:8000/docs`.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health & honest `execution_mode` |
| `GET` | `/api/overview` | Aggregated KPIs, performance trend series, recent runs |
| `GET` | `/api/simulations/templates` | Task templates, chaos catalog, environment definitions |
| `POST` | `/api/simulations/reset` | Return clean baseline Virtual Office state snapshot |
| `GET` | `/api/simulations` | List all persisted simulation runs |
| `POST` | `/api/simulations` | Execute a new LangGraph simulation run & persist logs |
| `GET` | `/api/simulations/{run_id}` | Full run detail including events, chaos, and breakdown |
| `POST` | `/api/simulations/{run_id}/inject` | Inject chaos event and re-run LangGraph evaluation |
| `DELETE` | `/api/simulations/{run_id}` | Delete a simulation run and cascading records |
| `GET` | `/api/agents/architecture` | 5-agent LangGraph topology metadata & weights |
| `GET` | `/api/analysis/failures` | Failure analysis & NetworkX DAG for latest failing run |
| `GET` | `/api/analysis/failures/{run_id}` | Failure analysis & NetworkX DAG for specific run |
| `GET` | `/api/arena/comparisons` | List all Agent Arena comparisons |
| `POST` | `/api/arena/compare` | Run paired Baseline vs Recovery-Enabled evaluation |
| `GET` | `/api/adaptive/insights` | Rule-based weak areas, history, and recommendations |
| `POST` | `/api/adaptive/generate` | Generate a targeted adaptive follow-up test scenario |
| `POST` | `/api/adaptive/execute` | Execute a generated adaptive recommendation |
| `GET` | `/api/reports` | List persisted evaluation reports |
| `POST` | `/api/reports/generate/{run_id}` | Build & save a structured quantitative report |
| `GET` | `/api/reports/{report_id}` | Retrieve full report JSON and Markdown |
| `GET` | `/api/reports/{report_id}/export` | Download report as `.md` file |

## Sample Request: `POST /api/simulations`

```json
{
  "objective": "Organize tomorrow's client meeting.",
  "template_id": "client_meeting",
  "environment": "virtual_office",
  "agent_type": "recovery_enabled",
  "difficulty": "medium",
  "chaos_events": [
    { "event_type": "calendar_outage", "trigger_step": 1 },
    { "event_type": "missing_document", "trigger_step": 2 }
  ]
}
```
