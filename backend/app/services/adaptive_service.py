"""
Rule-based Adaptive Intelligence Service for QUANTARA (MongoDB Atlas edition).

TRANSPARENCY NOTE:
This MVP uses explicit, auditable rule-based heuristics — NOT persistent ML training
or weight updates. It inspects actual past simulation_runs documents in MongoDB Atlas
to identify weak areas and recommend targeted follow-up tests.
"""

from collections import Counter
from typing import Any, Dict, List
import uuid
from pymongo import ASCENDING, DESCENDING
from pymongo.database import Database

from app.database.models import ensure_iso, utc_now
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


def get_adaptive_insights(db: Database) -> Dict[str, Any]:
    """Analyze real MongoDB failure logs and generate transparent rule-based insights."""
    runs = list(db.simulation_runs.find({}).sort("created_at", ASCENDING))

    service_failures = Counter()
    chaos_failures = Counter()
    chaos_total = Counter()
    total_failure_events = 0

    for run in runs:
        for ev in run.get("events", []):
            if ev.get("event_type") == "failure":
                total_failure_events += 1
                service_failures[ev.get("service") or "unknown"] += 1
        for ce in run.get("chaos_events", []):
            if ce.get("triggered"):
                ctype = ce["event_type"]
                chaos_total[ctype] += 1
                if not ce.get("resolved"):
                    chaos_failures[ctype] += 1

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

    history = [
        {
            "run_index": idx + 1,
            "run_id": r["id"],
            "label": f"#{idx + 1} ({'Rec' if r['agent_type'] == 'recovery_enabled' else 'Base'})",
            "agent_type": r["agent_type"],
            "difficulty": r["difficulty"],
            "resilience_score": r["resilience_score"],
            "recovery_success_score": r["recovery_success_score"],
            "task_completion_score": r["task_completion_score"],
            "is_sample": r.get("is_sample", False),
            "created_at": ensure_iso(r.get("created_at")),
        }
        for idx, r in enumerate(runs[-16:])
    ]

    recommendations = list(
        db.adaptive_recommendations.find({}).sort("created_at", DESCENDING).limit(12)
    )

    avg_score = round(sum(r["resilience_score"] for r in runs) / len(runs), 2) if runs else 0.0

    return {
        "adaptation_mode": "rule_based_mvp",
        "transparency_notice": (
            "Rule-based adaptive testing only: QUANTARA inspects real historical failure counts "
            "and unresolved chaos events to propose follow-up tests. It does not perform persistent ML weight training."
        ),
        "total_runs_analyzed": len(runs),
        "total_failure_events": total_failure_events,
        "average_resilience_score": avg_score,
        "recommended_global_difficulty": _next_difficulty(avg_score),
        "service_failure_counts": dict(service_failures),
        "weak_areas": weak_areas,
        "improvement_history": history,
        "recommendations": [
            {
                "id": rec["id"],
                "weak_area": rec["weak_area"],
                "failure_type": rec["failure_type"],
                "evidence_count": rec["evidence_count"],
                "current_difficulty": rec["current_difficulty"],
                "recommended_difficulty": rec["recommended_difficulty"],
                "recommended_objective": rec["recommended_objective"],
                "recommended_chaos": rec.get("recommended_chaos", []),
                "rationale": rec["rationale"],
                "rule_id": rec["rule_id"],
                "executed_run_id": rec.get("executed_run_id"),
                "created_at": ensure_iso(rec.get("created_at")),
            }
            for rec in recommendations
        ],
    }


def generate_targeted_recommendation(db: Database) -> Dict[str, Any]:
    """Create and persist one concrete follow-up test scenario targeting the weakest observed chaos area."""
    runs = list(db.simulation_runs.find({}))
    unresolved_counter = Counter()
    triggered_counter = Counter()
    for r in runs:
        for ce in r.get("chaos_events", []):
            if ce.get("triggered"):
                triggered_counter[ce["event_type"]] += 1
                if not ce.get("resolved"):
                    unresolved_counter[ce["event_type"]] += 1

    evidence = 0
    if unresolved_counter:
        top_chaos, evidence = unresolved_counter.most_common(1)[0]
        selected_rule = next((r for r in ADAPTATION_RULES if r["chaos_type"] == top_chaos), ADAPTATION_RULES[0])
    elif triggered_counter:
        top_chaos, evidence = triggered_counter.most_common(1)[0]
        selected_rule = next((r for r in ADAPTATION_RULES if r["chaos_type"] == top_chaos), ADAPTATION_RULES[0])
    else:
        selected_rule = ADAPTATION_RULES[0]

    avg_score = sum(r["resilience_score"] for r in runs) / len(runs) if runs else 60.0
    recommended_diff = _next_difficulty(avg_score)
    chaos_def = get_chaos_definition(selected_rule["chaos_type"])

    recommended_chaos = [
        {"event_type": selected_rule["chaos_type"], "trigger_step": chaos_def["default_trigger_step"]}
    ]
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

    rec_id = str(uuid.uuid4())
    now = utc_now()
    rec_doc = {
        "_id": rec_id,
        "id": rec_id,
        "weak_area": selected_rule["weak_area"],
        "failure_type": selected_rule["chaos_type"],
        "evidence_count": evidence,
        "current_difficulty": "medium",
        "recommended_difficulty": recommended_diff,
        "recommended_objective": selected_rule["objective"],
        "recommended_chaos": recommended_chaos,
        "rationale": rationale,
        "rule_id": selected_rule["rule_id"],
        "executed_run_id": None,
        "created_at": now,
    }
    db.adaptive_recommendations.insert_one(rec_doc)

    return {
        "id": rec_id,
        "weak_area": rec_doc["weak_area"],
        "failure_type": rec_doc["failure_type"],
        "evidence_count": rec_doc["evidence_count"],
        "current_difficulty": rec_doc["current_difficulty"],
        "recommended_difficulty": rec_doc["recommended_difficulty"],
        "recommended_objective": rec_doc["recommended_objective"],
        "recommended_chaos": rec_doc["recommended_chaos"],
        "rationale": rec_doc["rationale"],
        "rule_id": rec_doc["rule_id"],
        "executed_run_id": None,
        "created_at": ensure_iso(now),
    }
