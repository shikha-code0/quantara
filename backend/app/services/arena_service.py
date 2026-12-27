"""
Agent Arena Comparison Service for QUANTARA.

Executes Baseline Agent and Recovery-Enabled Agent under IDENTICAL conditions:
- Same objective
- Same initial Virtual Office state
- Same chaos events and trigger steps
- Same evaluation formula
"""

from typing import Any, Dict, List
import uuid
from sqlalchemy.orm import Session

from app.database.models import ArenaComparison, SimulationRun
from app.simulation.controller import controller


def run_arena_comparison(
    db: Session,
    *,
    objective: str,
    template_id: str | None = "client_meeting",
    difficulty: str = "medium",
    chaos_events: List[Dict[str, Any]] | None = None,
    is_sample: bool = False,
) -> Dict[str, Any]:
    # Default to two realistic disruptions if none specified so the comparison tests resilience
    effective_chaos = chaos_events or [
        {"event_type": "calendar_outage", "trigger_step": 1},
        {"event_type": "missing_document", "trigger_step": 2},
    ]

    baseline_run = controller.execute_simulation(
        db,
        objective=objective,
        template_id=template_id,
        environment="virtual_office",
        agent_type="baseline",
        difficulty=difficulty,
        chaos_events=effective_chaos,
        is_sample=is_sample,
    )

    recovery_run = controller.execute_simulation(
        db,
        objective=objective,
        template_id=template_id,
        environment="virtual_office",
        agent_type="recovery_enabled",
        difficulty=difficulty,
        chaos_events=effective_chaos,
        is_sample=is_sample,
    )

    delta = round(recovery_run.resilience_score - baseline_run.resilience_score, 2)
    if delta > 0:
        winner = "Recovery-Enabled Agent"
        summary = (
            f"Under identical chaos conditions ({len(effective_chaos)} disruption(s)), the Recovery-Enabled Agent "
            f"achieved a Resilience Score of {recovery_run.resilience_score}/100 vs {baseline_run.resilience_score}/100 "
            f"for the Baseline Agent (+{delta} points), completing {recovery_run.completed_tasks}/{recovery_run.total_tasks} "
            f"tasks compared to {baseline_run.completed_tasks}/{baseline_run.total_tasks}."
        )
    elif delta < 0:
        winner = "Baseline Agent"
        summary = (
            f"Baseline Agent scored {baseline_run.resilience_score}/100 vs {recovery_run.resilience_score}/100 "
            f"for Recovery-Enabled Agent ({delta} points)."
        )
    else:
        winner = "Tie"
        summary = (
            f"Both agents achieved identical Resilience Scores ({baseline_run.resilience_score}/100) "
            "under the selected configuration."
        )

    comparison = ArenaComparison(
        id=str(uuid.uuid4()),
        objective=objective,
        difficulty=difficulty,
        chaos_events=effective_chaos,
        baseline_run_id=baseline_run.id,
        recovery_run_id=recovery_run.id,
        winner=winner,
        score_delta=delta,
        summary=summary,
        is_sample=is_sample,
    )
    db.add(comparison)
    db.commit()
    db.refresh(comparison)

    return serialize_comparison(db, comparison)


def serialize_comparison(db: Session, comparison: ArenaComparison) -> Dict[str, Any]:
    baseline = db.query(SimulationRun).filter(SimulationRun.id == comparison.baseline_run_id).first()
    recovery = db.query(SimulationRun).filter(SimulationRun.id == comparison.recovery_run_id).first()

    def _run_metrics(r: SimulationRun | None) -> Dict[str, Any]:
        if not r:
            return {}
        return {
            "id": r.id,
            "agent_type": r.agent_type,
            "status": r.status,
            "resilience_score": r.resilience_score,
            "task_completion_score": r.task_completion_score,
            "recovery_success_score": r.recovery_success_score,
            "state_preservation_score": r.state_preservation_score,
            "repetition_avoidance_score": r.repetition_avoidance_score,
            "resource_efficiency_score": r.resource_efficiency_score,
            "score_interpretation": r.score_interpretation,
            "completed_tasks": r.completed_tasks,
            "total_tasks": r.total_tasks,
            "total_failures": r.total_failures,
            "successful_recoveries": r.successful_recoveries,
            "repeated_actions": r.repeated_actions,
            "tool_calls": r.tool_calls,
            "execution_time_ms": r.execution_time_ms,
        }

    return {
        "id": comparison.id,
        "objective": comparison.objective,
        "difficulty": comparison.difficulty,
        "chaos_events": comparison.chaos_events,
        "winner": comparison.winner,
        "score_delta": comparison.score_delta,
        "summary": comparison.summary,
        "is_sample": comparison.is_sample,
        "created_at": comparison.created_at.isoformat(),
        "baseline": _run_metrics(baseline),
        "recovery_enabled": _run_metrics(recovery),
    }
