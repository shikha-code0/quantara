"""Failure Analysis & NetworkX Dependency Graph API endpoints (MongoDB Atlas edition)."""

from collections import Counter
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException
from pymongo import DESCENDING
from pymongo.database import Database

from app.database.connection import get_db
from app.database.models import ensure_iso
from app.simulation.chaos_engine import CHAOS_MAP
from app.simulation.dependency_graph import build_dependency_graph

router = APIRouter(prefix="/api/analysis", tags=["Failure Analysis"])


def _build_run_analysis(run: Dict[str, Any]):
    events_list = [
        {
            "id": e.get("id", idx + 1),
            "step_number": e["step_number"],
            "agent_name": e["agent_name"],
            "event_type": e["event_type"],
            "task_id": e.get("task_id"),
            "service": e.get("service"),
            "status": e.get("status", "info"),
            "message": e["message"],
            "details": e.get("details") or {},
            "timestamp": ensure_iso(e.get("timestamp")),
        }
        for idx, e in enumerate(run.get("events", []))
    ]
    task_statuses = (run.get("metrics_breakdown") or {}).get("task_statuses", {})
    graph = build_dependency_graph(run.get("task_plan") or [], task_statuses, events_list)

    failed_events = [e for e in events_list if e["event_type"] in ("failure", "chaos", "retry", "recovery")]
    category_counts = Counter(
        (e.get("details") or {}).get("category", "Disruption")
        for e in events_list
        if e["event_type"] == "failure"
    )

    suggestions = []
    seen_codes = set()
    for ce in run.get("chaos_events", []):
        et = ce["event_type"]
        if et in CHAOS_MAP and et not in seen_codes:
            seen_codes.add(et)
            cdef = CHAOS_MAP[et]
            suggestions.append({
                "chaos_type": et,
                "label": cdef["label"],
                "resolved": bool(ce.get("resolved", False)),
                "category": cdef["category"],
                "suggestion": cdef["recovery_hint"],
            })

    return {
        "run_id": run["id"],
        "objective": run["objective"],
        "agent_type": run["agent_type"],
        "difficulty": run["difficulty"],
        "status": run["status"],
        "is_sample": run.get("is_sample", False),
        "resilience_score": run["resilience_score"],
        "total_failures": run["total_failures"],
        "successful_recoveries": run["successful_recoveries"],
        "failure_categories": [
            {"category": k, "count": v} for k, v in category_counts.items()
        ],
        "dependency_graph": graph,
        "failed_actions": [e for e in events_list if e["event_type"] == "failure"],
        "failure_timeline": failed_events,
        "recovery_suggestions": suggestions,
    }


@router.get("/failures")
def get_latest_failure_analysis(db: Database = Depends(get_db)):
    run_with_unrecovered = db.simulation_runs.find_one(
        {"status": {"$in": ["failed", "partial_failure"]}},
        sort=[("created_at", DESCENDING)],
    )
    run_with_fail = db.simulation_runs.find_one(
        {"total_failures": {"$gt": 0}},
        sort=[("created_at", DESCENDING)],
    )
    run = (
        run_with_unrecovered
        or run_with_fail
        or db.simulation_runs.find_one({}, sort=[("created_at", DESCENDING)])
    )
    if not run:
        return {
            "empty": True,
            "total_failures": 0,
            "runs": [],
            "analysis": None,
        }

    all_runs = [
        {
            "id": r["id"],
            "objective": r["objective"],
            "agent_type": r["agent_type"],
            "total_failures": r["total_failures"],
            "resilience_score": r["resilience_score"],
            "is_sample": r.get("is_sample", False),
            "created_at": ensure_iso(r.get("created_at")),
        }
        for r in db.simulation_runs.find(
            {},
            {"id": 1, "objective": 1, "agent_type": 1, "total_failures": 1, "resilience_score": 1, "is_sample": 1, "created_at": 1},
        ).sort("created_at", DESCENDING).limit(20)
    ]
    return {
        "empty": False,
        "runs": all_runs,
        "analysis": _build_run_analysis(run),
    }


@router.get("/failures/{run_id}")
def get_failure_analysis_for_run(run_id: str, db: Database = Depends(get_db)):
    run = db.simulation_runs.find_one({"_id": run_id})
    if not run:
        raise HTTPException(status_code=404, detail=f"Simulation '{run_id}' not found.")
    return _build_run_analysis(run)
