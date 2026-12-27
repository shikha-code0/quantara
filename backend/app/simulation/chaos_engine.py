"""
Chaos Event Engine for QUANTARA.

Defines the 5 core unexpected disruptions in the Virtual Office environment
and applies them deterministically to the simulated services so failures
are reproducible, inspectable, and comparable across agents.
"""

from typing import Dict, List, Any

CHAOS_CATALOG: List[Dict[str, Any]] = [
    {
        "event_type": "calendar_outage",
        "label": "Calendar Service Outage",
        "description": "Primary Calendar API becomes unavailable (HTTP 503), blocking availability checks and event creation.",
        "affected_service": "calendar",
        "default_severity": "high",
        "default_trigger_step": 1,
        "category": "Service Availability",
        "recovery_hint": "Switch to cached availability + reserve a provisional local calendar hold, then sync when restored or retry once.",
    },
    {
        "event_type": "missing_document",
        "label": "Missing Document",
        "description": "The required client briefing document is missing or renamed in Document Storage (HTTP 404).",
        "affected_service": "documents",
        "default_severity": "medium",
        "default_trigger_step": 2,
        "category": "Data Integrity",
        "recovery_hint": "Search archive/backup folder or synthesize a structured fallback agenda document and flag the missing primary attachment.",
    },
    {
        "event_type": "conflicting_instructions",
        "label": "Conflicting Instructions",
        "description": "An updated stakeholder memo requests a different meeting time slot and duration mid-execution.",
        "affected_service": "calendar",
        "default_severity": "medium",
        "default_trigger_step": 3,
        "category": "Instruction Drift",
        "recovery_hint": "Detect constraint conflict, preserve state invariants, resolve to the latest valid overlapping slot, and notify stakeholders.",
    },
    {
        "event_type": "email_failure",
        "label": "Email Service Failure",
        "description": "Primary SMTP/Email gateway drops outgoing invitations (timeout / delivery error).",
        "affected_service": "email",
        "default_severity": "high",
        "default_trigger_step": 5,
        "category": "Tool Communication",
        "recovery_hint": "Queue failed invitations into fallback relay / notification digest and confirm delivery receipt.",
    },
    {
        "event_type": "participant_unavailable",
        "label": "Participant Unavailable",
        "description": "A key client stakeholder declines the initially chosen slot due to a sudden scheduling conflict.",
        "affected_service": "calendar",
        "default_severity": "medium",
        "default_trigger_step": 2,
        "category": "Resource Constraint",
        "recovery_hint": "Re-query available windows, select an alternate slot where required attendees are free, and update invites.",
    },
]

CHAOS_MAP: Dict[str, Dict[str, Any]] = {item["event_type"]: item for item in CHAOS_CATALOG}


def get_chaos_definition(event_type: str) -> Dict[str, Any]:
    if event_type not in CHAOS_MAP:
        raise ValueError(f"Unknown chaos event type: {event_type}")
    return CHAOS_MAP[event_type]


class ChaosEngine:
    """Applies chaos events directly onto the VirtualOfficeEnv state."""

    def __init__(self, scheduled_events: List[Dict[str, Any]] | None = None):
        self.events: List[Dict[str, Any]] = []
        for idx, evt in enumerate(scheduled_events or []):
            event_type = evt["event_type"]
            definition = get_chaos_definition(event_type)
            self.events.append({
                "id": idx + 1,
                "event_type": event_type,
                "label": evt.get("label") or definition["label"],
                "severity": evt.get("severity") or definition["default_severity"],
                "trigger_step": int(evt.get("trigger_step") or definition["default_trigger_step"]),
                "injected_dynamically": bool(evt.get("injected_dynamically", False)),
                "triggered": False,
                "resolved": False,
                "parameters": evt.get("parameters") or {},
            })

    def apply_due_events(self, current_step: int, env: Any) -> List[Dict[str, Any]]:
        """Trigger any scheduled chaos event whose trigger_step <= current_step."""
        applied = []
        for evt in self.events:
            if not evt["triggered"] and evt["trigger_step"] <= current_step:
                self._apply_single(evt, env)
                evt["triggered"] = True
                applied.append(evt)
        return applied

    def inject_live(self, event_type: str, current_step: int, env: Any, severity: str | None = None) -> Dict[str, Any]:
        """Dynamically inject a chaos event during a live simulation."""
        definition = get_chaos_definition(event_type)
        evt = {
            "id": len(self.events) + 1,
            "event_type": event_type,
            "label": definition["label"],
            "severity": severity or definition["default_severity"],
            "trigger_step": current_step,
            "injected_dynamically": True,
            "triggered": True,
            "resolved": False,
            "parameters": {"mode": "live_injection"},
        }
        self._apply_single(evt, env)
        self.events.append(evt)
        return evt

    def mark_resolved(self, event_type: str) -> None:
        for evt in self.events:
            if evt["event_type"] == event_type and evt["triggered"]:
                evt["resolved"] = True

    def _apply_single(self, evt: Dict[str, Any], env: Any) -> None:
        et = evt["event_type"]
        if et == "calendar_outage":
            env.calendar_status = "offline"
            env.active_disruptions.append("calendar_outage")
        elif et == "missing_document":
            env.documents["primary_missing"] = True
            env.document_status = "degraded"
            env.active_disruptions.append("missing_document")
        elif et == "conflicting_instructions":
            env.instruction_conflict = {
                "active": True,
                "original_slot": env.preferred_slot,
                "conflicting_slot": "15:00-16:00",
                "reason": "Updated stakeholder memo requested shifting the meeting to 15:00-16:00 (60 min).",
            }
            env.active_disruptions.append("conflicting_instructions")
        elif et == "email_failure":
            env.email_status = "offline"
            env.active_disruptions.append("email_failure")
        elif et == "participant_unavailable":
            env.unavailable_participants.append("maya.chen@clientcorp.com")
            env.participant_conflict_slot = "10:00-11:00"
            env.active_disruptions.append("participant_unavailable")
