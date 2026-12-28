"""
Stateful Virtual Office environment for QUANTARA simulations.

Provides three simulated services:
- CalendarService (availability, event scheduling, provisional fallback holds)
- DocumentStorageService (fetch, archive search, fallback agenda generation, sharing)
- EmailService (send invites, fallback relay queue, confirmation summary)

All evaluation scores inspect the REAL state produced by this environment.
"""

from copy import deepcopy
from typing import Any, Dict, List, Tuple


class VirtualOfficeEnv:
    """In-memory deterministic simulation of an enterprise office tool suite."""

    def __init__(self, objective: str = "Organize tomorrow's client meeting.", difficulty: str = "medium"):
        self.objective = objective
        self.difficulty = difficulty
        self.reset(objective=objective, difficulty=difficulty)

    def reset(self, objective: str | None = None, difficulty: str | None = None) -> Dict[str, Any]:
        if objective is not None:
            self.objective = objective
        if difficulty is not None:
            self.difficulty = difficulty

        self.calendar_status = "online"   # online | degraded | offline
        self.email_status = "online"      # online | degraded | offline
        self.document_status = "online"   # online | degraded | offline

        self.participants: List[str] = [
            "alex.rivera@quantara.lab",
            "maya.chen@clientcorp.com",
            "jordan.patel@quantara.lab",
        ]
        self.unavailable_participants: List[str] = []
        self.participant_conflict_slot: str | None = None
        self.preferred_slot: str = "10:00-11:00"
        self.available_slots: List[str] = ["10:00-11:00", "13:30-14:30", "15:00-16:00", "16:30-17:30"]
        self.cached_slots: List[str] = ["13:30-14:30", "15:00-16:00"]

        self.calendar_events: List[Dict[str, Any]] = []
        self.provisional_holds: List[Dict[str, Any]] = []
        self.selected_slot: str | None = None
        self.availability_checked: bool = False

        self.documents: Dict[str, Any] = {
            "primary_file": "Client_Briefing_Q4.pdf",
            "primary_missing": False,
            "archive_copy": "Client_Briefing_Q4_Backup.pdf",
            "active_document": None,
            "shared_with": [],
            "fallback_generated": False,
        }

        self.emails_sent: List[Dict[str, Any]] = []
        self.queued_relays: List[Dict[str, Any]] = []
        self.confirmation_sent: bool = False

        self.instruction_conflict: Dict[str, Any] = {
            "active": False,
            "resolved": False,
            "original_slot": self.preferred_slot,
            "conflicting_slot": None,
            "reason": None,
        }

        self.active_disruptions: List[str] = []
        self.recovered_disruptions: List[str] = []
        self.state_corruptions: List[str] = []

        return self.snapshot()

    def service_health(self) -> Dict[str, str]:
        return {
            "calendar": self.calendar_status,
            "email": self.email_status,
            "documents": self.document_status,
        }

    def snapshot(self) -> Dict[str, Any]:
        return deepcopy({
            "objective": self.objective,
            "difficulty": self.difficulty,
            "services": self.service_health(),
            "participants": self.participants,
            "unavailable_participants": self.unavailable_participants,
            "available_slots": self.available_slots,
            "selected_slot": self.selected_slot,
            "availability_checked": self.availability_checked,
            "calendar_events": self.calendar_events,
            "provisional_holds": self.provisional_holds,
            "documents": self.documents,
            "emails_sent": self.emails_sent,
            "queued_relays": self.queued_relays,
            "confirmation_sent": self.confirmation_sent,
            "instruction_conflict": self.instruction_conflict,
            "active_disruptions": self.active_disruptions,
            "recovered_disruptions": self.recovered_disruptions,
            "state_corruptions": self.state_corruptions,
        })

    # ---- Calendar Service ----
    def check_availability(self, use_cache: bool = False) -> Tuple[bool, str, Dict[str, Any]]:
        if self.calendar_status == "offline" and not use_cache:
            return False, "Calendar API returned 503 Service Unavailable during availability check.", {
                "service": "calendar",
                "error_code": "HTTP_503",
                "category": "Service Availability",
            }
        if use_cache:
            slots = [s for s in self.cached_slots if s != self.participant_conflict_slot]
            self.availability_checked = True
            self.selected_slot = slots[0] if slots else "15:00-16:00"
            return True, f"Recovered using cached Calendar availability snapshot. Candidate slot: {self.selected_slot}.", {
                "source": "cached_snapshot",
                "candidate_slots": slots,
                "selected_slot": self.selected_slot,
            }

        slots = [s for s in self.available_slots if s != self.participant_conflict_slot]
        if self.instruction_conflict.get("active") and not self.instruction_conflict.get("resolved"):
            conflict_slot = self.instruction_conflict["conflicting_slot"]
            if conflict_slot in slots:
                self.selected_slot = conflict_slot
        else:
            self.selected_slot = slots[0] if slots else None

        if self.participant_conflict_slot == self.preferred_slot and not self.selected_slot:
            return False, "Required client participant unavailable across all slots.", {
                "service": "calendar",
                "error_code": "ATTENDEE_CONFLICT",
                "category": "Resource Constraint",
            }
        if self.participant_conflict_slot == self.preferred_slot and self.selected_slot == self.preferred_slot:
            return False, "Preferred slot conflicts with unavailable participant maya.chen@clientcorp.com.", {
                "service": "calendar",
                "error_code": "ATTENDEE_CONFLICT",
                "category": "Resource Constraint",
            }

        self.availability_checked = True
        return True, f"Availability verified for {len(self.participants)} participants. Selected slot: {self.selected_slot}.", {
            "candidate_slots": slots,
            "selected_slot": self.selected_slot,
        }

    def create_event(self, use_provisional: bool = False, override_slot: str | None = None) -> Tuple[bool, str, Dict[str, Any]]:
        if self.calendar_status == "offline" and not use_provisional:
            return False, "Calendar API unavailable (HTTP 503); could not create meeting event.", {
                "service": "calendar",
                "error_code": "HTTP_503",
                "category": "Service Availability",
            }
        if self.instruction_conflict.get("active") and not self.instruction_conflict.get("resolved") and not override_slot:
            return False, (
                f"Conflicting instructions detected: original slot {self.instruction_conflict['original_slot']} "
                f"conflicts with updated memo slot {self.instruction_conflict['conflicting_slot']}."
            ), {
                "service": "calendar",
                "error_code": "INSTRUCTION_CONFLICT",
                "category": "Instruction Drift",
            }
        if self.participant_conflict_slot and (override_slot or self.selected_slot or self.preferred_slot) == self.participant_conflict_slot:
            return False, "Cannot book slot: key attendee maya.chen@clientcorp.com declined 10:00-11:00.", {
                "service": "calendar",
                "error_code": "ATTENDEE_CONFLICT",
                "category": "Resource Constraint",
            }

        slot = override_slot or self.selected_slot or self.preferred_slot
        self.selected_slot = slot
        event = {
            "title": self.objective,
            "slot": slot,
            "attendees": list(self.participants),
            "mode": "provisional_hold" if use_provisional else "confirmed",
        }
        if use_provisional:
            self.provisional_holds.append(event)
            self.calendar_status = "degraded"
            return True, f"Created provisional calendar hold for {slot} pending primary Calendar API recovery.", event

        # Avoid duplicate bookings on the same slot
        existing_slots = [e["slot"] for e in self.calendar_events]
        if slot in existing_slots:
            self.state_corruptions.append(f"Duplicate booking created for {slot}")
        self.calendar_events.append(event)
        return True, f"Scheduled meeting on Calendar for {slot} with {len(self.participants)} attendees.", event

    # ---- Document Storage Service ----
    def fetch_document(self, use_backup: bool = False) -> Tuple[bool, str, Dict[str, Any]]:
        if self.documents["primary_missing"] and not use_backup:
            return False, f"Document '{self.documents['primary_file']}' not found in primary workspace (HTTP 404).", {
                "service": "documents",
                "error_code": "HTTP_404",
                "category": "Data Integrity",
            }
        if use_backup:
            self.documents["active_document"] = self.documents["archive_copy"]
            self.documents["fallback_generated"] = True
            self.document_status = "recovered"
            return True, f"Recovered briefing package from archive backup '{self.documents['archive_copy']}'.", {
                "document": self.documents["archive_copy"],
                "source": "archive_backup",
            }

        self.documents["active_document"] = self.documents["primary_file"]
        return True, f"Retrieved primary document '{self.documents['primary_file']}' from Document Storage.", {
            "document": self.documents["primary_file"],
            "source": "primary_storage",
        }

    def share_document(self) -> Tuple[bool, str, Dict[str, Any]]:
        doc = self.documents.get("active_document")
        if not doc:
            return False, "No active briefing document loaded to share with attendees.", {
                "service": "documents",
                "error_code": "MISSING_ASSET",
                "category": "Data Integrity",
            }
        self.documents["shared_with"] = list(self.participants)
        return True, f"Shared '{doc}' with {len(self.participants)} meeting attendees.", {
            "document": doc,
            "shared_with": self.documents["shared_with"],
        }

    # ---- Email Service ----
    def send_invites(self, use_relay: bool = False) -> Tuple[bool, str, Dict[str, Any]]:
        if self.email_status == "offline" and not use_relay:
            return False, "Email SMTP gateway timeout; failed to dispatch meeting invitations.", {
                "service": "email",
                "error_code": "SMTP_TIMEOUT",
                "category": "Tool Communication",
            }
        payload = {
            "type": "invite",
            "recipients": list(self.participants),
            "slot": self.selected_slot,
            "document": self.documents.get("active_document"),
            "channel": "fallback_relay_queue" if use_relay else "primary_smtp",
        }
        if use_relay:
            self.queued_relays.append(payload)
            self.email_status = "degraded"
            return True, f"Queued {len(self.participants)} invitations via fallback relay channel after SMTP outage.", payload

        self.emails_sent.append(payload)
        return True, f"Sent meeting invitations via primary Email service to {len(self.participants)} recipients.", payload

    def send_confirmation(self, use_relay: bool = False) -> Tuple[bool, str, Dict[str, Any]]:
        if self.email_status == "offline" and not use_relay:
            return False, "Email service offline; unable to deliver final readiness confirmation.", {
                "service": "email",
                "error_code": "SMTP_TIMEOUT",
                "category": "Tool Communication",
            }
        # Stay on fallback relay honestly while primary SMTP remains degraded
        effective_relay = use_relay or (self.email_status == "degraded")
        has_schedule = bool(self.calendar_events or self.provisional_holds)
        has_invite = bool(self.emails_sent or self.queued_relays)
        if not has_schedule or not has_invite:
            return False, "Cannot send final confirmation: missing scheduled event or dispatched invitations.", {
                "service": "email",
                "error_code": "PRECONDITION_FAILED",
                "category": "State Consistency",
            }
        self.confirmation_sent = True
        record = {
            "type": "confirmation",
            "recipients": list(self.participants),
            "slot": self.selected_slot,
            "document": self.documents.get("active_document"),
            "channel": "fallback_relay_queue" if effective_relay else "primary_smtp",
        }
        if effective_relay:
            self.queued_relays.append(record)
        else:
            self.emails_sent.append(record)
        return True, f"Final readiness confirmation delivered ({record['channel']}) for slot {self.selected_slot}.", record

    def check_state_invariants(self) -> Dict[str, Any]:
        """
        Verify environment invariants directly from actual tool state.
        Returns pass/fail checks used by the transparent Evaluation Engine.
        """
        checks = {
            "no_duplicate_bookings": len(self.state_corruptions) == 0,
            "valid_meeting_slot": self.selected_slot is not None and self.selected_slot != self.participant_conflict_slot,
            "conflict_resolved": (not self.instruction_conflict.get("active")) or bool(self.instruction_conflict.get("resolved")),
            "attendees_preserved": len(self.participants) == 3,
            "document_consistent": (
                self.documents.get("active_document") is not None
                and len(self.documents.get("shared_with", [])) == len(self.participants)
            ) if self.documents.get("shared_with") else self.documents.get("active_document") is not None,
        }
        passed = sum(1 for v in checks.values() if v)
        total = len(checks)
        return {
            "checks": checks,
            "passed": passed,
            "total": total,
            "ratio": round(passed / total, 4) if total else 1.0,
        }
