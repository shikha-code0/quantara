"""Overview Dashboard API endpoint (MongoDB Atlas edition)."""

from fastapi import APIRouter, Depends
from pymongo import DESCENDING
from pymongo.database import Database

from app.config import settings
from app.database.connection import get_db
from app.database.models import ensure_iso

router = APIRouter(prefix="/api", tags=["Overview"])


@router.get("/overview")
def get_overview(db: Database = Depends(get_db)):
    runs = list(db.simulation_runs.find({}, {"events": 0, "initial_env_state": 0, "final_env_state": 0}).sort("created_at", DESCENDING))
    total_runs = len(runs)

    if total_runs == 0:
        return {
            "total_simulations": 0,
            "avg_resilience_score": 0.0,
            "recovery_success_rate": 0.0,
            "task_completion_rate": 0.0,
            "execution_mode": settings.active_execution_mode,
            "sample_count": 0,
            "performance_series": [],
            "recent_simulations": [],
        }

    avg_resilience = round(sum(r["resilience_score"] for r in runs) / total_runs, 1)
    avg_completion = round(sum(r["task_completion_score"] for r in runs) / total_runs, 1)

    runs_with_failures = [r for r in runs if r.get("total_failures", 0) > 0]
    if runs_with_failures:
        total_fail = sum(r["total_failures"] for r in runs_with_failures)
        total_rec = sum(r["successful_recoveries"] for r in runs_with_failures)
        recovery_rate = round(min(100.0, (total_rec / total_fail) * 100.0), 1)
    else:
        recovery_rate = 100.0

    chrono = list(reversed(runs[:10]))
    performance_series = [
        {
            "label": f"Run {idx + 1}",
            "run_id": r["id"],
            "agent_type": r["agent_type"],
            "resilience_score": r["resilience_score"],
            "task_completion_score": r["task_completion_score"],
            "recovery_success_score": r["recovery_success_score"],
            "is_sample": r.get("is_sample", False),
        }
        for idx, r in enumerate(chrono)
    ]

    recent = [
        {
            "id": r["id"],
            "objective": r["objective"],
            "agent_type": r["agent_type"],
            "difficulty": r["difficulty"],
            "status": r["status"],
            "resilience_score": r["resilience_score"],
            "score_interpretation": r["score_interpretation"],
            "completed_tasks": r["completed_tasks"],
            "total_tasks": r["total_tasks"],
            "total_failures": r["total_failures"],
            "successful_recoveries": r["successful_recoveries"],
            "execution_mode": r["execution_mode"],
            "is_sample": r.get("is_sample", False),
            "created_at": ensure_iso(r.get("created_at")),
        }
        for r in runs[:6]
    ]

    return {
        "total_simulations": total_runs,
        "avg_resilience_score": avg_resilience,
        "recovery_success_rate": recovery_rate,
        "task_completion_rate": avg_completion,
        "execution_mode": settings.active_execution_mode,
        "sample_count": sum(1 for r in runs if r.get("is_sample")),
        "performance_series": performance_series,
        "recent_simulations": recent,
    }
