"""Agent Arena Comparison API endpoints (MongoDB Atlas edition)."""

from fastapi import APIRouter, Depends, HTTPException
from pymongo import DESCENDING
from pymongo.database import Database

from app.database.connection import get_db
from app.schemas.simulation import ArenaCompareRequest
from app.services.arena_service import run_arena_comparison, serialize_comparison

router = APIRouter(prefix="/api/arena", tags=["Agent Arena"])


@router.get("/comparisons")
def list_comparisons(db: Database = Depends(get_db)):
    rows = list(db.arena_comparisons.find({}).sort("created_at", DESCENDING))
    return [serialize_comparison(db, row) for row in rows]


@router.post("/compare", status_code=201)
def compare_agents(payload: ArenaCompareRequest, db: Database = Depends(get_db)):
    try:
        result = run_arena_comparison(
            db,
            objective=payload.objective.strip(),
            template_id=payload.template_id,
            difficulty=payload.difficulty,
            chaos_events=[c.model_dump() for c in payload.chaos_events],
            is_sample=False,
        )
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
