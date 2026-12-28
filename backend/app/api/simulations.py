"""Simulation Lab & Live Simulation API endpoints (MongoDB Atlas edition)."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pymongo import DESCENDING
from pymongo.database import Database

from app.database.connection import get_db
from app.database.models import strip_mongo_id
from app.schemas.simulation import (
    CreateSimulationRequest,
    InjectChaosRequest,
    SimulationDetailOut,
    SimulationSummaryOut,
)
from app.simulation.chaos_engine import CHAOS_CATALOG
from app.simulation.controller import controller
from app.simulation.task_templates import TASK_TEMPLATES
from app.simulation.virtual_office import VirtualOfficeEnv

router = APIRouter(prefix="/api/simulations", tags=["Simulations"])


@router.get("/templates")
def get_templates():
    return {
        "templates": TASK_TEMPLATES,
        "chaos_catalog": CHAOS_CATALOG,
        "environments": [
            {
                "id": "virtual_office",
                "name": "Virtual Office",
                "description": "Simulated enterprise workspace featuring Calendar, Document Storage, and Email services.",
                "services": ["calendar", "documents", "email"],
            }
        ],
    }


@router.post("/reset")
def reset_environment():
    """Return a clean baseline Virtual Office environment state snapshot."""
    env = VirtualOfficeEnv()
    return {
        "status": "reset",
        "message": "Virtual Office environment reset to clean baseline state (all services online).",
        "environment": env.snapshot(),
    }


@router.get("", response_model=List[SimulationSummaryOut])
def list_simulations(db: Database = Depends(get_db)):
    docs = list(
        db.simulation_runs.find(
            {},
            {"_id": 0, "events": 0, "chaos_events": 0, "initial_env_state": 0, "final_env_state": 0},
        ).sort("created_at", DESCENDING)
    )
    return docs


@router.post("", response_model=SimulationDetailOut, status_code=201)
def create_and_run_simulation(payload: CreateSimulationRequest, db: Database = Depends(get_db)):
    try:
        run = controller.execute_simulation(
            db,
            objective=payload.objective.strip(),
            template_id=payload.template_id,
            environment=payload.environment,
            agent_type=payload.agent_type,
            difficulty=payload.difficulty,
            chaos_events=[c.model_dump() for c in payload.chaos_events],
            is_sample=False,
        )
        return run
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Simulation execution error: {exc}") from exc


@router.get("/{run_id}", response_model=SimulationDetailOut)
def get_simulation(run_id: str, db: Database = Depends(get_db)):
    doc = db.simulation_runs.find_one({"_id": run_id})
    if not doc:
        raise HTTPException(status_code=404, detail=f"Simulation '{run_id}' not found.")
    return strip_mongo_id(doc)


@router.post("/{run_id}/inject", response_model=SimulationDetailOut)
def inject_chaos_event(run_id: str, payload: InjectChaosRequest, db: Database = Depends(get_db)):
    doc = db.simulation_runs.find_one({"_id": run_id})
    if not doc:
        raise HTTPException(status_code=404, detail=f"Simulation '{run_id}' not found.")
    try:
        updated = controller.inject_chaos_and_rerun(
            db,
            run=strip_mongo_id(doc),
            event_type=payload.event_type,
            severity=payload.severity,
        )
        return updated
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/{run_id}")
def delete_simulation(run_id: str, db: Database = Depends(get_db)):
    doc = db.simulation_runs.find_one({"_id": run_id})
    if not doc:
        raise HTTPException(status_code=404, detail=f"Simulation '{run_id}' not found.")
    db.arena_comparisons.delete_many(
        {"$or": [{"baseline_run_id": run_id}, {"recovery_run_id": run_id}]}
    )
    db.evaluation_reports.delete_many({"run_id": run_id})
    db.simulation_runs.delete_one({"_id": run_id})
    return {"deleted": True, "id": run_id}
