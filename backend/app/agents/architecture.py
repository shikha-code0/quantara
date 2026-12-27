"""
Agent Studio architecture metadata describing QUANTARA's 5 LangGraph agents
and how they exchange state across conditional transitions.
"""

AGENT_ARCHITECTURE = {
    "orchestrator": "LangGraph StateGraph",
    "max_steps_guard": 25,
    "agents": [
        {
            "id": "planner",
            "name": "Planner Agent",
            "role": "Task Decomposition & Dependency Planning",
            "description": "Breaks high-level objectives into an ordered, dependency-aware task plan mapped to Virtual Office services.",
            "inputs": ["Objective string", "Environment snapshot", "Task template context"],
            "outputs": ["Structured task_plan DAG", "Initial task_statuses", "Execution strategy"],
            "next_nodes": ["executor"],
            "accent": "violet",
        },
        {
            "id": "executor",
            "name": "Executor Agent",
            "role": "Tool Invocation & State Mutation",
            "description": "Executes the next unblocked task by calling Calendar, Document Storage, or Email services and logging every tool action.",
            "inputs": ["Next pending task", "Virtual Office tools", "Active recovery override"],
            "outputs": ["Tool response", "Updated environment state", "Execution event log"],
            "next_nodes": ["monitor"],
            "accent": "blue",
        },
        {
            "id": "monitor",
            "name": "Monitor Agent",
            "role": "Progress Tracking & Failure Detection",
            "description": "Inspects tool results, detects service outages or conflicts, catches repeated action loops, and enforces step limits.",
            "inputs": ["Latest tool result", "Action signature history", "Retry & step budgets"],
            "outputs": ["Failure alerts", "Loop warnings", "Conditional route decision"],
            "next_nodes": ["executor", "recovery", "evaluator"],
            "accent": "cyan",
        },
        {
            "id": "recovery",
            "name": "Recovery Agent",
            "role": "Adaptive Remediation & Fallback Execution",
            "description": "Selects targeted recovery playbooks (cached availability, provisional hold, archive backup, slot re-selection, relay queue).",
            "inputs": ["Failure details", "Affected service", "Chaos disruption type"],
            "outputs": ["Recovery action result", "Resolved disruption flag", "Updated task status"],
            "next_nodes": ["monitor", "executor", "evaluator"],
            "accent": "emerald",
        },
        {
            "id": "evaluator",
            "name": "Evaluator Agent",
            "role": "State Verification & Quantitative Scoring",
            "description": "Verifies final environment invariants and computes the transparent 0-100 Resilience Score from real execution logs.",
            "inputs": ["Final Virtual Office state", "All ExecutionEvents", "State invariant checks"],
            "outputs": ["Weighted Resilience Score", "Component breakdown", "Interpretation label"],
            "next_nodes": ["end"],
            "accent": "amber",
        },
    ],
    "edges": [
        {"id": "e1", "source": "planner", "target": "executor", "label": "Plan created", "type": "default"},
        {"id": "e2", "source": "executor", "target": "monitor", "label": "Tool result", "type": "default"},
        {"id": "e3", "source": "monitor", "target": "executor", "label": "Success / Next task", "type": "success"},
        {"id": "e4", "source": "monitor", "target": "recovery", "label": "Failure (Recovery-Enabled)", "type": "warning"},
        {"id": "e5", "source": "recovery", "target": "executor", "label": "Recovered -> Continue", "type": "recovery"},
        {"id": "e6", "source": "recovery", "target": "evaluator", "label": "Unrecoverable / Done", "type": "error"},
        {"id": "e7", "source": "monitor", "target": "evaluator", "label": "All complete / Baseline fail / Max steps", "type": "default"},
    ],
}
