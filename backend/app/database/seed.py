"""
Initial database seeding using the REAL SimulationController.

If the database is empty and SEED_SAMPLE_DATA=true, runs an authentic
Baseline vs Recovery-Enabled Arena comparison plus one clean run so the
user immediately sees real LangGraph traces, NetworkX graphs, and verified
metrics — every seeded record is explicitly marked `is_sample=True`.
"""

from sqlalchemy.orm import Session

from app.config import settings
from app.database.models import SimulationRun
from app.services.adaptive_service import generate_targeted_recommendation
from app.services.arena_service import run_arena_comparison
from app.services.report_service import generate_report
from app.simulation.controller import controller


def seed_initial_data(db: Session) -> None:
    if not settings.SEED_SAMPLE_DATA:
        return
    if db.query(SimulationRun).count() > 0:
        return

    # 1. Run a real paired Arena comparison under Calendar Outage + Missing Document
    comparison = run_arena_comparison(
        db,
        objective="Organize tomorrow's client meeting.",
        template_id="client_meeting",
        difficulty="medium",
        chaos_events=[
            {"event_type": "calendar_outage", "trigger_step": 1},
            {"event_type": "missing_document", "trigger_step": 2},
        ],
        is_sample=True,
    )

    # 2. Run a real clean baseline run (no chaos) for contrast
    controller.execute_simulation(
        db,
        objective="Coordinate next week's quarterly executive review with leadership.",
        template_id="quarterly_review",
        agent_type="recovery_enabled",
        difficulty="easy",
        chaos_events=[],
        is_sample=True,
    )

    # 3. Run a real multi-chaos run (email failure + participant unavailable)
    controller.execute_simulation(
        db,
        objective="Schedule the engineering incident postmortem and share the timeline report.",
        template_id="incident_postmortem",
        agent_type="recovery_enabled",
        difficulty="hard",
        chaos_events=[
            {"event_type": "participant_unavailable", "trigger_step": 2},
            {"event_type": "email_failure", "trigger_step": 5},
        ],
        is_sample=True,
    )

    # 4. Generate one initial rule-based adaptive recommendation from the real failure logs
    generate_targeted_recommendation(db)

    # 5. Generate one persisted sample evaluation report linked to the Arena recovery run
    recovery_run_id = comparison["recovery_enabled"]["id"]
    generate_report(db, run_id=recovery_run_id, comparison_id=comparison["id"])
