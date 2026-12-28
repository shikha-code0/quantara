"""
Initial MongoDB seeding using the REAL SimulationController.

If the `simulation_runs` collection is empty and SEED_SAMPLE_DATA=true,
runs an authentic Baseline vs Recovery-Enabled Arena comparison plus clean
and multi-chaos runs — every seeded record is explicitly marked `is_sample=True`.
"""

from pymongo.database import Database

from app.config import settings
from app.services.adaptive_service import generate_targeted_recommendation
from app.services.arena_service import run_arena_comparison
from app.services.report_service import generate_report
from app.simulation.controller import controller


def seed_initial_data(db: Database) -> None:
    if not settings.SEED_SAMPLE_DATA:
        return
    if db.simulation_runs.count_documents({}) > 0:
        return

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

    controller.execute_simulation(
        db,
        objective="Coordinate next week's quarterly executive review with leadership.",
        template_id="quarterly_review",
        agent_type="recovery_enabled",
        difficulty="easy",
        chaos_events=[],
        is_sample=True,
    )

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

    generate_targeted_recommendation(db)

    recovery_run_id = comparison["recovery_enabled"]["id"]
    generate_report(db, run_id=recovery_run_id, comparison_id=comparison["id"])
