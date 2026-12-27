# Interview Preparation & Hands-On Coding Guide — QUANTARA

This guide covers the **manual coding exercises**, **interview questions**, and **knowledge checks** for learning every layer of QUANTARA.

## Hands-On Manual Coding Tasks

### Task 1 — Add a Health Metadata Field (FastAPI)
- **File:** `backend/app/main.py`
- **Location:** Inside `health_check()`
- **Write:** Add `"version": "1.0.0"` and `"database": "sqlite"` to the returned dict.
- **Why:** Helps monitoring tools inspect runtime environment metadata.
- **Expected Output:** `GET /api/health` includes the new fields.
- **Test:** Open `http://127.0.0.1:8000/api/health`.

### Task 2 — Add a New Chaos Event (Chaos Engine)
- **File:** `backend/app/simulation/chaos_engine.py`
- **Location:** Append to `CHAOS_CATALOG` and add a matching `elif` branch inside `_apply_single()`.
- **Write:** Define `room_double_booked` affecting `calendar` service.
- **Why:** Demonstrates how disruptions mutate environment state cleanly.
- **Expected Output:** Appears automatically in Simulation Lab cards.
- **Test:** `GET /api/simulations/templates` and verify it is listed in `chaos_catalog`.

### Task 3 — Customize an Agent Node (LangGraph)
- **File:** `backend/app/agents/nodes.py`
- **Location:** Inside `monitor_node()`
- **Write:** Add a warning event whenever `tool_calls > 10`.
- **Why:** Shows how Monitor Agent inspects cross-step state and emits telemetry.
- **Expected Output:** High-call runs show an extra efficiency warning in Live Simulation.
- **Test:** Run `.\.venv\Scripts\pytest.exe -v` and launch a multi-chaos simulation.

### Task 4 — Experiment with Scoring Weights (Evaluator)
- **File:** `backend/app/evaluation/engine.py`
- **Location:** `WEIGHTS` dictionary at top of file.
- **Write:** Temporarily test `task_completion: 0.35`, `recovery_success: 0.30` (sum must equal `1.0`).
- **Why:** Understand how weighted composite metrics shift agent rankings.
- **Expected Output:** Updated weighted contributions in Reports.
- **Test:** Run `pytest` and compare an Arena benchmark.

### Task 5 — Add a Filter Button in React
- **File:** `frontend/src/pages/OverviewPage.jsx`
- **Location:** Above the Recent Simulation Activity grid.
- **Write:** Add a state `onlyRecovery` and filter `overview.recent_simulations` before `.map()`.
- **Why:** Builds confidence with React state and derived UI rendering.
- **Expected Output:** Clicking toggles showing all runs vs only Recovery-Enabled runs.
- **Test:** Open `http://localhost:5173` and click the toggle button.

---

## Interview Questions

### 5 Basic Questions
1. What problem does QUANTARA solve compared to standard AI agent demos?
2. What are the 5 agents in QUANTARA and what is each agent's role?
3. Why does QUANTARA use SQLite for persistence?
4. What is the difference between the Baseline Agent and Recovery-Enabled Agent?
5. How does the frontend communicate with the FastAPI backend?

### 5 Technical Questions
1. Explain how LangGraph `StateGraph` conditional edges route between `monitor`, `recovery`, and `evaluator`.
2. How does QUANTARA prevent infinite loops during agent execution?
3. How does NetworkX compute blocked downstream tasks when `T1` fails?
4. Explain the 40/25/15/10/10 Resilience Score formula and how division by zero is handled when zero failures occur.
5. Why does the backend store API keys in `.env` and expose `execution_mode` honestly to the UI?

### 2 Architecture Questions
1. If you scaled QUANTARA to run 10,000 parallel agent evaluations, which components would you swap out first (e.g., SQLite → PostgreSQL, synchronous runner → task queue)?
2. How would you upgrade the rule-based Adaptive Intelligence module into a genuine multi-armed bandit or RL curriculum generator without losing explainability?

---

## Knowledge Check (Answer Before Next Module)
1. In `backend/app/agents/nodes.py`, which node decides whether to escalate a failure to `recovery_node` or stop execution?
2. In `backend/app/evaluation/engine.py`, what happens to `recovery_success_score` when `total_failures == 0` and all tasks succeed?
3. In `frontend/src/services/api.js`, why is every backend call centralized in one helper instead of calling `fetch` separately in every page?
