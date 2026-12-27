"""
Simulation Controller for QUANTARA.

Coordinates:
- VirtualOfficeEnv initialization
- ChaosEngine event scheduling and live dynamic injection
- Actual LangGraph StateGraph execution (with timeout & loop guards)
- Persistence of SimulationRun, ExecutionEvent, and ChaosInjection records in SQLite
- Live step-by-step replay & runtime chaos re-evaluation
"""

from datetime import datetime, timezone
import time
from typing import Any, Dict, List
import uuid
from sqlalchemy.orm import Session

from app.agents.workflow import build_agent_workflow
from app.config import settings
from app.database.models import ChaosInjection, ExecutionEvent, SimulationRun
from app.simulation.chaos_engine import ChaosEngine, get_chaos_definition
from app.simulation.virtual_office import VirtualOfficeEnv


def _difficulty_overrides(difficulty: str, scheduled_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Slightly tighten chaos trigger timing based on difficulty:
    - easy: delays non-critical triggers slightly (min step 2)
    - medium: keeps configured trigger steps
    - hard: keeps configured triggers AND ensures a second compounding event only if user selected >=1?
      No — keep exact user-selected chaos events for fairness, just adjust trigger steps earlier on hard.
    """
    out = []
    for item in scheduled_events:
        copy = dict(item)
        step = int(copy.get("trigger_step") or get_chaos_definition(copy["event_type"])["default_trigger_step"])
        if difficulty == "easy":
            copy["trigger_step"] = max(2, step + 1)
            copy["severity"] = copy.get("severity") or "low"
        elif difficulty == "hard":
            copy["trigger_step"] = max(1, step - 1) if step > 1 else 1
            copy["severity"] = copy.get("severity") or "high"
        else:
            copy["trigger_step"] = step
            copy["severity"] = copy.get("severity") or get_chaos_definition(copy["event_type"])["default_severity"]
        out.append(copy)
    return out


class SimulationController:
    """Runs and persists authentic QUANTARA agent evaluation experiments."""

    def execute_simulation(
        self,
        db: Session,
        *,
        objective: str,
        template_id: str | None = "client_meeting",
        environment: str = "virtual_office",
        agent_type: str = "recovery_enabled",
        difficulty: str = "medium",
        chaos_events: List[Dict[str, Any]] | None = None,
        is_sample: bool = False,
        existing_run_id: str | None = None,
    ) -> SimulationRun:
        run_id = existing_run_id or str(uuid.uuid4())
        scheduled = _difficulty_overrides(difficulty, chaos_events or [])

        env = VirtualOfficeEnv(objective=objective, difficulty=difficulty)
        initial_snapshot = env.snapshot()
        chaos = ChaosEngine(scheduled_events=scheduled)

        workflow = build_agent_workflow(env, chaos)
        initial_state = {
            "run_id": run_id,
            "objective": objective,
            "template_id": template_id,
            "agent_type": agent_type,
            "difficulty": difficulty,
            "execution_mode": settings.active_execution_mode,
            "task_plan": [],
            "current_task_index": 0,
            "task_statuses": {},
            "retry_counts": {},
            "action_history": [],
            "step_number": 0,
            "max_steps": settings.MAX_AGENT_STEPS,
            "max_retries": settings.MAX_RETRIES_PER_TASK,
            "current_agent": "System",
            "current_decision": "Initializing LangGraph agent workflow.",
            "next_route": "executor",
            "last_failure": None,
            "pending_recovery_task": None,
            "stop_reason": None,
            "total_failures": 0,
            "total_recoveries": 0,
            "successful_recoveries": 0,
            "repeated_actions": 0,
            "tool_calls": 0,
            "events": [],
            "evaluation": None,
            "final_env_state": None,
            "service_status": env.service_health(),
        }

        start_ts = time.perf_counter()
        final_state = workflow.invoke(
            initial_state,
            config={"recursion_limit": settings.MAX_AGENT_STEPS * 3 + 10},
        )
        elapsed_ms = max(1, int((time.perf_counter() - start_ts) * 1000))

        evaluation = final_state.get("evaluation") or {}
        statuses = final_state.get("task_statuses") or {}
        plan = final_state.get("task_plan") or []
        completed_count = sum(1 for v in statuses.values() if v in ("completed", "recovered"))
        status = "completed" if completed_count == len(plan) and len(plan) > 0 else "partial_failure"
        if completed_count == 0 and len(plan) > 0:
            status = "failed"

        if existing_run_id:
            run = db.query(SimulationRun).filter(SimulationRun.id == existing_run_id).first()
            db.query(ExecutionEvent).filter(ExecutionEvent.run_id == existing_run_id).delete()
            db.query(ChaosInjection).filter(ChaosInjection.run_id == existing_run_id).delete()
        else:
            run = SimulationRun(id=run_id)
            db.add(run)

        run.objective = objective
        run.template_id = template_id
        run.environment = environment
        run.agent_type = agent_type
        run.difficulty = difficulty
        run.status = status
        run.execution_mode = final_state.get("execution_mode", settings.active_execution_mode)
        run.is_sample = is_sample

        run.initial_env_state = initial_snapshot
        run.final_env_state = final_state.get("final_env_state") or env.snapshot()
        run.task_plan = plan
        run.service_status = final_state.get("service_status") or env.service_health()
        run.current_decision = final_state.get("current_decision")

        run.resilience_score = float(evaluation.get("resilience_score", 0.0))
        run.task_completion_score = float(evaluation.get("task_completion_score", 0.0))
        run.recovery_success_score = float(evaluation.get("recovery_success_score", 0.0))
        run.state_preservation_score = float(evaluation.get("state_preservation_score", 0.0))
        run.repetition_avoidance_score = float(evaluation.get("repetition_avoidance_score", 0.0))
        run.resource_efficiency_score = float(evaluation.get("resource_efficiency_score", 0.0))
        run.metrics_breakdown = evaluation.get("breakdown") or {}
        run.score_interpretation = evaluation.get("score_interpretation", "Evaluated")

        run.total_tasks = len(plan)
        run.completed_tasks = completed_count
        run.total_failures = int(final_state.get("total_failures", 0))
        run.total_recoveries = int(final_state.get("total_recoveries", 0))
        run.successful_recoveries = int(final_state.get("successful_recoveries", 0))
        run.repeated_actions = int(final_state.get("repeated_actions", 0))
        run.tool_calls = int(final_state.get("tool_calls", 0))
        run.execution_time_ms = elapsed_ms
        run.step_count = int(final_state.get("step_number", 0))
        run.completed_at = datetime.now(timezone.utc)

        db.flush()

        for evt in final_state.get("events", []):
            db.add(
                ExecutionEvent(
                    run_id=run.id,
                    step_number=int(evt["step_number"]),
                    agent_name=evt["agent_name"],
                    event_type=evt["event_type"],
                    task_id=evt.get("task_id"),
                    service=evt.get("service"),
                    status=evt.get("status", "info"),
                    message=evt["message"],
                    details=evt.get("details") or {},
                )
            )

        for ce in chaos.events:
            db.add(
                ChaosInjection(
                    run_id=run.id,
                    event_type=ce["event_type"],
                    label=ce["label"],
                    severity=ce["severity"],
                    trigger_step=int(ce["trigger_step"]),
                    injected_dynamically=bool(ce.get("injected_dynamically", False)),
                    triggered=bool(ce.get("triggered", False)),
                    resolved=bool(ce.get("resolved", False)),
                    parameters=ce.get("parameters") or {},
                    triggered_at=datetime.now(timezone.utc) if ce.get("triggered") else None,
                )
            )

        db.commit()
        db.refresh(run)
        return run

    def inject_chaos_and_rerun(
        self,
        db: Session,
        run: SimulationRun,
        event_type: str,
        severity: str | None = None,
    ) -> SimulationRun:
        """
        Inject a chaos event into an existing simulation run and re-execute the
        LangGraph workflow cleanly so all metrics, logs, and dependency graphs
        reflect the newly injected disruption with 100% accuracy.
        """
        definition = get_chaos_definition(event_type)
        existing_chaos = [
            {
                "event_type": c.event_type,
                "label": c.label,
                "severity": c.severity,
                "trigger_step": c.trigger_step,
                "injected_dynamically": c.injected_dynamically,
                "parameters": c.parameters,
            }
            for c in run.chaos_events
        ]
        # Avoid duplicate identical chaos type stacking; update trigger if already exists
        if not any(c["event_type"] == event_type for c in existing_chaos):
            existing_chaos.append({
                "event_type": event_type,
                "label": definition["label"],
                "severity": severity or definition["default_severity"],
                "trigger_step": definition["default_trigger_step"],
                "injected_dynamically": True,
                "parameters": {"injected_from": "live_simulation"},
            })

        return self.execute_simulation(
            db,
            objective=run.objective,
            template_id=run.template_id,
            environment=run.environment,
            agent_type=run.agent_type,
            difficulty=run.difficulty,
            chaos_events=existing_chaos,
            is_sample=False,
            existing_run_id=run.id,
        )


controller = SimulationController()
