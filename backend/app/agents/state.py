"""
Shared LangGraph State schema for QUANTARA multi-agent orchestration.

Every node in the StateGraph reads from and returns partial updates to
this TypedDict state so execution flow, retries, failures, and recovery
decisions remain fully inspectable and deterministic.
"""

from typing import Any, Dict, List, Optional, TypedDict


class QuantaraAgentState(TypedDict, total=False):
    run_id: str
    objective: str
    template_id: Optional[str]
    agent_type: str             # "baseline" | "recovery_enabled"
    difficulty: str
    execution_mode: str         # "deterministic_engine" | "llm_openai" | "llm_gemini"

    # Environment & Chaos references (managed via controller registry for non-JSON Python objects)
    task_plan: List[Dict[str, Any]]
    current_task_index: int
    task_statuses: Dict[str, str]   # pending | completed | failed | recovered | blocked
    retry_counts: Dict[str, int]
    action_history: List[str]       # tracks tool call signatures to detect repeated actions

    # Flow control
    step_number: int
    max_steps: int
    max_retries: int
    current_agent: str
    current_decision: str
    next_route: str                 # executor | monitor | recovery | evaluator | end
    last_failure: Optional[Dict[str, Any]]
    pending_recovery_task: Optional[Dict[str, Any]]
    stop_reason: Optional[str]

    # Counters derived from real tool calls
    total_failures: int
    total_recoveries: int
    successful_recoveries: int
    repeated_actions: int
    tool_calls: int

    # Recorded trace events (also persisted to SQLite)
    events: List[Dict[str, Any]]
    evaluation: Optional[Dict[str, Any]]
    final_env_state: Optional[Dict[str, Any]]
    service_status: Optional[Dict[str, str]]
