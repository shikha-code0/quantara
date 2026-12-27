# Agent Workflow — LangGraph StateGraph

QUANTARA orchestrates five specialized agents using `langgraph.graph.StateGraph` (`backend/app/agents/workflow.py`).

## Nodes

1. **`planner` (`planner_node`)**: Decomposes the user's objective into 6 dependency-ordered tasks (`T1`–`T6`) across Calendar, Document Storage, and Email services.
2. **`executor` (`executor_node`)**: Triggers scheduled chaos events due at the current step, logs tool signature for repeated-action detection, and calls the Virtual Office service method.
3. **`monitor` (`monitor_node`)**: Enforces `MAX_AGENT_STEPS`, checks failures, routes `recovery_enabled` agents to `recovery`, lets `baseline` agents perform one naive identical retry before marking downstream tasks `blocked`, and transitions to `evaluator` when finished.
4. **`recovery` (`recovery_node`)**: Executes targeted playbooks:
   - `calendar_outage` (`HTTP_503`) → cached availability snapshot / provisional calendar hold
   - `missing_document` (`HTTP_404`) → archive backup copy retrieval
   - `conflicting_instructions` (`INSTRUCTION_CONFLICT`) → adopt latest valid memo slot & resolve flag
   - `participant_unavailable` (`ATTENDEE_CONFLICT`) → re-negotiate alternate free slot
   - `email_failure` (`SMTP_TIMEOUT`) → fallback relay queue delivery
5. **`evaluator` (`evaluator_node`)**: Inspects real Virtual Office state invariants and runs `calculate_resilience_metrics()` to emit the weighted 0–100 score.

## Conditional Edges
- `planner` → `executor`
- `executor` → `monitor`
- `monitor` → `executor` | `recovery` | `evaluator`
- `recovery` → `executor` | `evaluator`
- `evaluator` → `END`

## Infinite-Loop Protection
- Hard `MAX_AGENT_STEPS=25` check inside `monitor_node`.
- LangGraph `recursion_limit = MAX_AGENT_STEPS * 3 + 10`.
- Per-task retry cap `MAX_RETRIES_PER_TASK=2`.
