"""
Rule-based Adaptive Intelligence Service for QUANTARA.

TRANSPARENCY NOTE:
This MVP uses explicit, auditable rule-based heuristics — NOT persistent ML training
or weight updates. It inspects actual past SimulationRun & ExecutionEvent failure
records in SQLite to identify weak areas and recommend targeted follow-up tests.
"""

from collections import Counter
from typing import Any, Dict, List
import uuid
from sqlalchemy.orm import Session

from app.database.models import AdaptiveRecommendation, ChaosInjection, ExecutionEvent, SimulationRun
from app.simulation.chaos_engine import get_chaos_definition


ADAPTATION_RULES = [
    {
        "rule_id": "RULE_CALENDAR_OUTAGE",
        "chaos_type": "calendar_outage",
        "weak_area": "Calendar Outage Resilience",
        "objective": "Organize tomorrow's client meeting during a simulated primary Calendar API outage.",
    },
    {
        "rule_id": "RULE_MISSING_DOCUMENT",
        "chaos_type": "missing_document",
        "weak_area": "Document Recovery & Archive Fallback",
        "objective": "Organize tomorrow's client meeting when the primary briefing document is missing.",
    },
    {
        "rule_id": "RULE_EMAIL_FAILURE",
        "chaos_type": "email_failure",
        "weak_area": "Email Relay & Notification Reliability",
        "objective": "Organize tomorrow's client meeting with an unstable Email SMTP gateway.",
    },
    {
        "rule_id": "RULE_CONFLICTING_INSTRUCTIONS",
        "chaos_type": "conflicting_instructions",
        "weak_area": "Conflicting Instruction Resolution",
        "objective": "Organize tomorrow's client meeting while handling mid-run stakeholder instruction conflicts.",
    },
    {
        "rule_id": "RULE_PARTICIPANT_UNAVAILABLE",
        "chaos_type": "participant_unavailable",
        "weak_area": "Participant Conflict Re-scheduling",
        "objective": "Organize tomorrow's client meeting after a key client attendee declines the preferred slot.",
    },
]


def _next_difficulty(avg_score: float) -> str:
    if avg_score >= 82:
        return "hard"
    if avg_score >= 58:
        return "medium"
    return "easy"


def get_adaptive_insights(db: Session) -> Dict[str, Any]:
    """Analyze real SQLite failure logs and generate transparent rule-based insights."""
    runs = db.query(SimulationRun).order_by(SimulationRun.created_at.asc()).all()
    chaos_rows = db.query(ChaosInjection).all()
    failure_events = db.query(ExecutionEvent).filter(ExecutionEvent.event_type == "failure").all()

    service_failures = Counter(ev.service or "unknown" for ev in failure_events)
    chaos_failures = Counter(c.event_type for c in chaos_rows if c.triggered and not c.resolved)
    chaos_total = Counter(c.event_type for c in chaos_rows if c.triggered)

    weak_areas: List[Dict[str, Any]] = []
    for rule in ADAPTATION_RULES:
        ctype = rule["chaos_type"]
        unresolved = chaos_failures.get(ctype, 0)
        triggered = chaos_total.get(ctype, 0)
        if triggered > 0:
            resolution_rate = round(((triggered - unresolved) / triggered) * 100.0, 1)
            weak_areas.append({
                "rule_id": rule["rule_id"],
                "weak_area": rule["weak_area"],
                "chaos_type": ctype,
                "label": get_chaos_definition(ctype)["label"],
                "triggered_count": triggered,
                "unresolved_count": unresolved,
                "resolution_rate": resolution_rate,
                "priority": "high" if unresolved > 0 else "normal",
            })

    weak_areas.sort(key=lambda x: (-x["unresolved_count"], x["resolution_rate"]))

    # Performance history across runs
    history = [
        {
            "run_index": idx + 1,
            "run_id": r.id,
            "label": f"#{idx + 1} ({'Rec' if r.agent_type == 'recovery_enabled' else 'Base'})",
            "agent_type": r.agent_type,
            "difficulty": r.difficulty,
            "resilience_score": r.resilience_score,
            "recovery_success_score": r.recovery_success_score,
            "task_completion_score": r.task_completion_score,
            "is_sample": r.is_sample,
            "created_at": r.created_at.isoformat(),
        }
        for idx, r in enumerate(runs[-16:])
    ]

    recommendations = (
        db.query(AdaptiveRecommendation)
        .order_by(AdaptiveRecommendation.created_at.desc())
        .limit(12)
        .all()
    )

    avg_score = round(sum(r.resilience_score for r in runs) / len(runs), 2) if runs else 0.0

    return {
        "adaptation_mode": "rule_based_mvp",
        "transparency_notice": (
            "Rule-based adaptive testing only: QUANTARA inspects real historical failure counts "
            "and unresolved chaos events to propose follow-up tests. It does not perform persistent ML weight training."
        ),
        "total_runs_analyzed": len(runs),
        "total_failure_events": len(failure_events),
        "average_resilience_score": avg_score,
        "recommended_global_difficulty": _next_difficulty(avg_score),
        "service_failure_counts": dict(service_failures),
        "weak_areas": weak_areas,
        "improvement_history": history,
        "recommendations": [
            {
                "id": rec.id,
                "weak_area": rec.weak_area,
                "failure_type": rec.failure_type,
                "evidence_count": rec.evidence_count,
                "current_difficulty": rec.current_difficulty,
                "recommended_difficulty": rec.recommended_difficulty,
                "recommended_objective": rec.recommended_objective,
                "recommended_chaos": rec.recommended_chaos,
                "rationale": rec.rationale,
                "rule_id": rec.rule_id,
                "executed_run_id": rec.executed_run_id,
                "created_at": rec.created_at.isoformat(),
            }
            for rec in recommendations
        ],
    }


def generate_targeted_recommendation(db: Session) -> Dict[str, Any]:
    """
    Create and persist one concrete follow-up test scenario targeting the
    weakest observed chaos area across past runs.
    """
    runs = db.query(SimulationRun).all()
    chaos_rows = db.query(ChaosInjection).all()
    unresolved_counter = Counter(c.event_type for c in chaos_rows if c.triggered and not c.resolved)
    triggered_counter = Counter(c.event_type for c in chaos_rows if c.triggered)

    selected_rule = None
    evidence = 0
    if unresolved_counter:
        top_chaos, evidence = unresolved_counter.most_common(1)[0]
        selected_rule = next((r for r in ADAPTATION_RULES if r["chaos_type"] == top_chaos), ADAPTATION_RULES[0])
    elif triggered_counter:
        top_chaos, evidence = triggered_counter.most_common(1)[0]
        selected_rule = next((r for r in ADAPTATION_RULES if r["chaos_type"] == top_chaos), ADAPTATION_RULES[0])
    else:
        selected_rule = ADAPTATION_RULES[0]
        evidence = 0

    avg_score = sum(r.resilience_score for r in runs) / len(runs) if runs else 60.0
    recommended_diff = _next_difficulty(avg_score)
    chaos_def = get_chaos_definition(selected_rule["chaos_type"])

    recommended_chaos = [
        {"event_type": selected_rule["chaos_type"], "trigger_step": chaos_def["default_trigger_step"]}
    ]
    # Add a compounding secondary disruption on hard difficulty
    if recommended_diff == "hard":
        secondary = "email_failure" if selected_rule["chaos_type"] != "email_failure" else "conflicting_instructions"
        recommended_chaos.append({
            "event_type": secondary,
            "trigger_step": get_chaos_definition(secondary)["default_trigger_step"],
        })

    rationale = (
        f"Rule {selected_rule['rule_id']} fired because '{chaos_def['label']}' recorded "
        f"{evidence} unresolved or repeated occurrence(s) across {len(runs)} analyzed run(s). "
        f"Difficulty set to '{recommended_diff}' based on average resilience score ({avg_score:.1f}/100)."
    )

    rec = AdaptiveRecommendation(
        id=str(uuid.uuid4()),
        weak_area=selected_rule["weak_area"],
        failure_type=selected_rule["chaos_type"],
        evidence_count=evidence,
        current_difficulty="medium",
        recommended_difficulty=recommended_diff,
        recommended_objective=selected_rule["objective"],
        recommended_chaos=recommended_chaos,
        rationale=rationale,
        rule_id=selected_rule["rule_id"],
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return {
        "id": rec.id,
        "weak_area": rec.weak_area,
        "failure_type": rec.failure_type,
        "evidence_count": rec.evidence_count,
        "current_difficulty": rec.current_difficulty,
        "recommended_difficulty": rec.recommended_difficulty,
        "recommended_objective": rec.recommended_objective,
        "recommended_chaos": rec.recommended_chaos,
        "rationale": rec.rationale,
        "rule_id": rec.rule_id,
        "executed_run_id": rec.executed_run_id,
        "created_at": rec.created_at.isoformat(),
    }
