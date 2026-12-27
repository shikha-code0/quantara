"""Adaptive Intelligence API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import AdaptiveRecommendation
from app.schemas.simulation import ExecuteAdaptiveRequest
from app.services.adaptive_service import generate_targeted_recommendation, get_adaptive_insights
from app.simulation.controller import controller

router = APIRouter(prefix="/api/adaptive", tags=["Adaptive Intelligence"])


@router.get("/insights")
def adaptive_insights(db: Session = Depends(get_db)):
    return get_adaptive_insights(db)


@router.post("/generate", status_code=201)
def generate_adaptive_scenario(db: Session = Depends(get_db)):
    return generate_targeted_recommendation(db)


@router.post("/execute")
def execute_adaptive_scenario(payload: ExecuteAdaptiveRequest, db: Session = Depends(get_db)):
    rec = (
        db.query(AdaptiveRecommendation)
        .filter(AdaptiveRecommendation.id == payload.recommendation_id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Adaptive recommendation not found.")

    run = controller.execute_simulation(
        db,
        objective=rec.recommended_objective,
        template_id="client_meeting",
        environment="virtual_office",
        agent_type="recovery_enabled",
        difficulty=rec.recommended_difficulty,
        chaos_events=rec.recommended_chaos,
        is_sample=False,
    )
    rec.executed_run_id = run.id
    db.commit()
    return {
        "recommendation_id": rec.id,
        "run_id": run.id,
        "resilience_score": run.resilience_score,
        "status": run.status,
        "score_interpretation": run.score_interpretation,
    }
