"""
One-time idempotent migration script: SQLite (quantara.db) -> MongoDB Atlas.

Reads all existing records from SQLite without modifying or deleting quantara.db,
embeds each run's ExecutionEvent and ChaosInjection rows inside its MongoDB
simulation_runs document, and upserts all collections cleanly.
"""

from datetime import datetime, timezone
from pymongo import MongoClient, ASCENDING, DESCENDING

from app.config import settings
from app.database.connection import SessionLocal
from app.database.models import (
    AdaptiveRecommendation,
    ArenaComparison,
    EvaluationReport,
    SimulationRun,
)


def _ensure_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def migrate():
    uri = (settings.MONGODB_URI or "").strip()
    if not uri:
        raise RuntimeError("MONGODB_URI is not configured in backend/.env")

    client = MongoClient(uri, serverSelectionTimeoutMS=10000)
    mdb = client[settings.MONGODB_DB_NAME]

    # Create helpful indexes before inserting
    mdb.simulation_runs.create_index([("created_at", DESCENDING)])
    mdb.simulation_runs.create_index([("status", ASCENDING)])
    mdb.arena_comparisons.create_index([("created_at", DESCENDING)])
    mdb.adaptive_recommendations.create_index([("created_at", DESCENDING)])
    mdb.evaluation_reports.create_index([("created_at", DESCENDING)])
    mdb.evaluation_reports.create_index([("run_id", ASCENDING)])

    db = SessionLocal()
    try:
        runs = db.query(SimulationRun).all()
        for r in runs:
            doc = {
                "_id": r.id,
                "id": r.id,
                "objective": r.objective,
                "template_id": r.template_id,
                "environment": r.environment,
                "agent_type": r.agent_type,
                "difficulty": r.difficulty,
                "status": r.status,
                "execution_mode": r.execution_mode,
                "is_sample": bool(r.is_sample),
                "initial_env_state": r.initial_env_state or {},
                "final_env_state": r.final_env_state or {},
                "task_plan": r.task_plan or [],
                "service_status": r.service_status or {},
                "current_decision": r.current_decision,
                "resilience_score": float(r.resilience_score),
                "task_completion_score": float(r.task_completion_score),
                "recovery_success_score": float(r.recovery_success_score),
                "state_preservation_score": float(r.state_preservation_score),
                "repetition_avoidance_score": float(r.repetition_avoidance_score),
                "resource_efficiency_score": float(r.resource_efficiency_score),
                "metrics_breakdown": r.metrics_breakdown or {},
                "total_tasks": int(r.total_tasks),
                "completed_tasks": int(r.completed_tasks),
                "total_failures": int(r.total_failures),
                "total_recoveries": int(r.total_recoveries),
                "successful_recoveries": int(r.successful_recoveries),
                "repeated_actions": int(r.repeated_actions),
                "tool_calls": int(r.tool_calls),
                "execution_time_ms": int(r.execution_time_ms),
                "step_count": int(r.step_count),
                "score_interpretation": r.score_interpretation,
                "error_message": r.error_message,
                "created_at": _ensure_utc(r.created_at),
                "completed_at": _ensure_utc(r.completed_at),
                "events": [
                    {
                        "id": int(e.id),
                        "step_number": int(e.step_number),
                        "agent_name": e.agent_name,
                        "event_type": e.event_type,
                        "task_id": e.task_id,
                        "service": e.service,
                        "status": e.status,
                        "message": e.message,
                        "details": e.details or {},
                        "timestamp": _ensure_utc(e.timestamp),
                    }
                    for e in r.events
                ],
                "chaos_events": [
                    {
                        "id": int(c.id),
                        "event_type": c.event_type,
                        "label": c.label,
                        "severity": c.severity,
                        "trigger_step": int(c.trigger_step),
                        "injected_dynamically": bool(c.injected_dynamically),
                        "triggered": bool(c.triggered),
                        "resolved": bool(c.resolved),
                        "parameters": c.parameters or {},
                        "triggered_at": _ensure_utc(c.triggered_at),
                    }
                    for c in r.chaos_events
                ],
            }
            mdb.simulation_runs.replace_one({"_id": doc["_id"]}, doc, upsert=True)

        comparisons = db.query(ArenaComparison).all()
        for c in comparisons:
            doc = {
                "_id": c.id,
                "id": c.id,
                "objective": c.objective,
                "difficulty": c.difficulty,
                "chaos_events": c.chaos_events or [],
                "baseline_run_id": c.baseline_run_id,
                "recovery_run_id": c.recovery_run_id,
                "winner": c.winner,
                "score_delta": float(c.score_delta),
                "summary": c.summary,
                "is_sample": bool(c.is_sample),
                "created_at": _ensure_utc(c.created_at),
            }
            mdb.arena_comparisons.replace_one({"_id": doc["_id"]}, doc, upsert=True)

        recommendations = db.query(AdaptiveRecommendation).all()
        for rec in recommendations:
            doc = {
                "_id": rec.id,
                "id": rec.id,
                "weak_area": rec.weak_area,
                "failure_type": rec.failure_type,
                "evidence_count": int(rec.evidence_count),
                "current_difficulty": rec.current_difficulty,
                "recommended_difficulty": rec.recommended_difficulty,
                "recommended_objective": rec.recommended_objective,
                "recommended_chaos": rec.recommended_chaos or [],
                "rationale": rec.rationale,
                "rule_id": rec.rule_id,
                "executed_run_id": rec.executed_run_id,
                "created_at": _ensure_utc(rec.created_at),
            }
            mdb.adaptive_recommendations.replace_one({"_id": doc["_id"]}, doc, upsert=True)

        reports = db.query(EvaluationReport).all()
        for rep in reports:
            doc = {
                "_id": rep.id,
                "id": rep.id,
                "run_id": rep.run_id,
                "comparison_id": rep.comparison_id,
                "title": rep.title,
                "report_data": rep.report_data or {},
                "markdown_content": rep.markdown_content,
                "created_at": _ensure_utc(rep.created_at),
            }
            mdb.evaluation_reports.replace_one({"_id": doc["_id"]}, doc, upsert=True)

        print("MIGRATION_SUMMARY:")
        print(f"  simulation_runs:          SQLite={len(runs)} | MongoDB={mdb.simulation_runs.count_documents({})}")
        print(f"  arena_comparisons:        SQLite={len(comparisons)} | MongoDB={mdb.arena_comparisons.count_documents({})}")
        print(f"  adaptive_recommendations: SQLite={len(recommendations)} | MongoDB={mdb.adaptive_recommendations.count_documents({})}")
        print(f"  evaluation_reports:       SQLite={len(reports)} | MongoDB={mdb.evaluation_reports.count_documents({})}")
        total_events = sum(len(doc.get("events", [])) for doc in mdb.simulation_runs.find({}, {"events": 1}))
        total_chaos = sum(len(doc.get("chaos_events", [])) for doc in mdb.simulation_runs.find({}, {"chaos_events": 1}))
        print(f"  embedded_events:          {total_events}")
        print(f"  embedded_chaos_events:    {total_chaos}")
    finally:
        db.close()
        client.close()


if __name__ == "__main__":
    migrate()
