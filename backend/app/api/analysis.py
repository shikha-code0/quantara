"""Failure Analysis & NetworkX Dependency Graph API endpoints."""

from collections import Counter
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import ExecutionEvent, SimulationRun
from app.simulation.chaos_engine import CHAOS_MAP
from app.simulation.dependency_graph import build_dependency_graph

router = APIRouter(prefix="/api/analysis", tags=["Failure Analysis"])


def _build_run_analysis(run: SimulationRun):
    events_list = [
        {
            "id": e.id,
            "step_number": e.step_number,
            "agent_name": e.agent_name,
            "event_type": e.event_type,
            "task_id": e.task_id,
            "service": e.service,
            "status": e.status,
            "message": e.message,
            "details": e.details,
            "timestamp": e.timestamp.isoformat(),
        }
        for e in run.events
    ]
    task_statuses = (run.metrics_breakdown or {}).get("task_statuses", {})
    graph = build_dependency_graph(run.task_plan or [], task_statuses, events_list)

    failed_events = [e for e in events_list if e["event_type"] in ("failure", "chaos", "retry", "recovery")]
    category_counts = Counter(
        (e.get("details") or {}).get("category", "Disruption")
        for e in events_list
        if e["event_type"] == "failure"
    )

    suggestions = []
    seen_codes = set()
    for ce in run.chaos_events:
        if ce.event_type in CHAOS_MAP and ce.event_type not in seen_codes:
            seen_codes.add(ce.event_type)
            cdef = CHAOS_MAP[ce.event_type]
            suggestions.append({
                "chaos_type": ce.event_type,
                "label": cdef["label"],
                "resolved": ce.resolved,
                "category": cdef["category"],
                "suggestion": cdef["recovery_hint"],
            })

    return {
        "run_id": run.id,
        "objective": run.objective,
        "agent_type": run.agent_type,
        "difficulty": run.difficulty,
        "status": run.status,
        "is_sample": run.is_sample,
        "resilience_score": run.resilience_score,
        "total_failures": run.total_failures,
        "successful_recoveries": run.successful_recoveries,
        "failure_categories": [
            {"category": k, "count": v} for k, v in category_counts.items()
        ],
        "dependency_graph": graph,
        "failed_actions": [e for e in events_list if e["event_type"] == "failure"],
        "failure_timeline": failed_events,
        "recovery_suggestions": suggestions,
    }


@router.get("/failures")
def get_latest_failure_analysis(db: Session = Depends(get_db)):
    # Prefer the most recent unrecovered/partial failure run so users immediately see blocked downstream DAG propagation
    run_with_unrecovered = (
        db.query(SimulationRun)
        .filter(SimulationRun.status.in_(["failed", "partial_failure"]))
        .order_by(SimulationRun.created_at.desc())
        .first()
    )
    run_with_fail = (
        db.query(SimulationRun)
        .filter(SimulationRun.total_failures > 0)
        .order_by(SimulationRun.created_at.desc())
        .first()
    )
    run = run_with_unrecovered or run_with_fail or db.query(SimulationRun).order_by(SimulationRun.created_at.desc()).first()
    if not run:
        return {
            "empty": True,
            "total_failures": 0,
            "runs": [],
            "analysis": None,
        }
    all_runs = [
        {
            "id": r.id,
            "objective": r.objective,
            "agent_type": r.agent_type,
            "total_failures": r.total_failures,
            "resilience_score": r.resilience_score,
            "is_sample": r.is_sample,
            "created_at": r.created_at.isoformat(),
        }
        for r in db.query(SimulationRun).order_by(SimulationRun.created_at.desc()).limit(20).all()
    ]
    return {
        "empty": False,
        "runs": all_runs,
        "analysis": _build_run_analysis(run),
    }


@router.get("/failures/{run_id}")
def get_failure_analysis_for_run(run_id: str, db: Session = Depends(get_db)):
    run = db.query(SimulationRun).filter(SimulationRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail=f"Simulation '{run_id}' not found.")
    return _build_run_analysis(run)
