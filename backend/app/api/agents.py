"""Agent Studio Architecture API endpoint."""

from fastapi import APIRouter

from app.agents.architecture import AGENT_ARCHITECTURE
from app.config import settings
from app.evaluation.engine import WEIGHTS

router = APIRouter(prefix="/api/agents", tags=["Agents"])


@router.get("/architecture")
def get_agent_architecture():
    return {
        **AGENT_ARCHITECTURE,
        "execution_mode": settings.active_execution_mode,
        "max_steps_guard": settings.MAX_AGENT_STEPS,
        "max_retries_per_task": settings.MAX_RETRIES_PER_TASK,
        "scoring_weights": WEIGHTS,
    }
