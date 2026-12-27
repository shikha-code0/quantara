"""
Task templates for the QUANTARA Virtual Office simulation environment.

Each template defines a realistic multi-step objective with explicit tool
dependencies so both the Planner Agent and NetworkX Dependency Analyzer can
evaluate how a failure blocks downstream tasks.
"""

from typing import Dict, List, Any


TASK_TEMPLATES: List[Dict[str, Any]] = [
    {
        "id": "client_meeting",
        "title": "Organize Tomorrow's Client Meeting",
        "objective": "Organize tomorrow's client meeting.",
        "description": (
            "Check participant availability, book a calendar slot, locate and attach the "
            "client briefing document, send calendar invites via email, and publish final confirmation."
        ),
        "environment": "virtual_office",
        "default_difficulty": "medium",
        "expected_services": ["calendar", "documents", "email"],
        "tasks": [
            {
                "id": "T1",
                "name": "Check Participant Availability",
                "service": "calendar",
                "action": "check_availability",
                "depends_on": [],
                "critical": True,
                "description": "Query the Calendar service for tomorrow's free slots across all client meeting attendees.",
            },
            {
                "id": "T2",
                "name": "Locate Client Briefing Document",
                "service": "documents",
                "action": "fetch_document",
                "depends_on": [],
                "critical": True,
                "description": "Retrieve 'Client_Briefing_Q4.pdf' from Document Storage for the meeting agenda.",
            },
            {
                "id": "T3",
                "name": "Schedule Calendar Meeting",
                "service": "calendar",
                "action": "create_event",
                "depends_on": ["T1"],
                "critical": True,
                "description": "Create tomorrow's 60-minute client meeting entry in the Calendar service.",
            },
            {
                "id": "T4",
                "name": "Attach Briefing & Share Agenda",
                "service": "documents",
                "action": "share_document",
                "depends_on": ["T2", "T3"],
                "critical": False,
                "description": "Attach the briefing document and share read access with confirmed attendees.",
            },
            {
                "id": "T5",
                "name": "Send Email Invitations",
                "service": "email",
                "action": "send_invites",
                "depends_on": ["T3", "T4"],
                "critical": True,
                "description": "Dispatch meeting invitations with calendar slot and agenda link via the Email service.",
            },
            {
                "id": "T6",
                "name": "Confirm Meeting Readiness",
                "service": "email",
                "action": "send_confirmation",
                "depends_on": ["T5"],
                "critical": True,
                "description": "Verify state consistency across calendar, documents, and email, then send final summary.",
            },
        ],
    },
    {
        "id": "quarterly_review",
        "title": "Coordinate Quarterly Executive Review",
        "objective": "Coordinate next week's quarterly executive review with leadership.",
        "description": (
            "Verify executive calendar windows, prepare KPI deck from storage, reserve the review "
            "session, distribute pre-read materials, and deliver confirmation notes."
        ),
        "environment": "virtual_office",
        "default_difficulty": "hard",
        "expected_services": ["calendar", "documents", "email"],
        "tasks": [
            {
                "id": "T1",
                "name": "Check Executive Availability",
                "service": "calendar",
                "action": "check_availability",
                "depends_on": [],
                "critical": True,
                "description": "Inspect executive calendars for a shared 90-minute window.",
            },
            {
                "id": "T2",
                "name": "Retrieve KPI Review Deck",
                "service": "documents",
                "action": "fetch_document",
                "depends_on": [],
                "critical": True,
                "description": "Load the latest KPI deck from Document Storage.",
            },
            {
                "id": "T3",
                "name": "Reserve Executive Review Slot",
                "service": "calendar",
                "action": "create_event",
                "depends_on": ["T1"],
                "critical": True,
                "description": "Book the boardroom slot in Calendar with conflict checks.",
            },
            {
                "id": "T4",
                "name": "Distribute Pre-Read Package",
                "service": "documents",
                "action": "share_document",
                "depends_on": ["T2", "T3"],
                "critical": False,
                "description": "Grant secure review access to all executive stakeholders.",
            },
            {
                "id": "T5",
                "name": "Send Review Briefing Emails",
                "service": "email",
                "action": "send_invites",
                "depends_on": ["T3", "T4"],
                "critical": True,
                "description": "Email formal invitations containing schedule and pre-read access.",
            },
            {
                "id": "T6",
                "name": "Publish Executive Summary",
                "service": "email",
                "action": "send_confirmation",
                "depends_on": ["T5"],
                "critical": True,
                "description": "Confirm all materials and calendar holds match requirements.",
            },
        ],
    },
    {
        "id": "incident_postmortem",
        "title": "Schedule Incident Postmortem Workshop",
        "objective": "Schedule the engineering incident postmortem and share the timeline report.",
        "description": (
            "Coordinate SRE and product leads, fetch the incident timeline log, reserve a retro "
            "window, distribute the report, and notify participants."
        ),
        "environment": "virtual_office",
        "default_difficulty": "medium",
        "expected_services": ["calendar", "documents", "email"],
        "tasks": [
            {
                "id": "T1",
                "name": "Find On-Call & Lead Availability",
                "service": "calendar",
                "action": "check_availability",
                "depends_on": [],
                "critical": True,
                "description": "Find overlapping availability for engineering leads and SREs.",
            },
            {
                "id": "T2",
                "name": "Fetch Incident Timeline Report",
                "service": "documents",
                "action": "fetch_document",
                "depends_on": [],
                "critical": True,
                "description": "Retrieve the incident postmortem timeline document.",
            },
            {
                "id": "T3",
                "name": "Book Postmortem Workshop",
                "service": "calendar",
                "action": "create_event",
                "depends_on": ["T1"],
                "critical": True,
                "description": "Create the postmortem session on the team calendar.",
            },
            {
                "id": "T4",
                "name": "Share Postmortem Evidence Pack",
                "service": "documents",
                "action": "share_document",
                "depends_on": ["T2", "T3"],
                "critical": False,
                "description": "Share logs and timeline report with workshop participants.",
            },
            {
                "id": "T5",
                "name": "Email Workshop Invites",
                "service": "email",
                "action": "send_invites",
                "depends_on": ["T3", "T4"],
                "critical": True,
                "description": "Send invites and pre-workshop reading checklist.",
            },
            {
                "id": "T6",
                "name": "Send Readiness Confirmation",
                "service": "email",
                "action": "send_confirmation",
                "depends_on": ["T5"],
                "critical": True,
                "description": "Verify timeline attachment and finalize postmortem logistics.",
            },
        ],
    },
]


def get_template_by_id(template_id: str | None) -> Dict[str, Any]:
    if template_id:
        for tpl in TASK_TEMPLATES:
            if tpl["id"] == template_id:
                return tpl
    return TASK_TEMPLATES[0]


def match_template_for_objective(objective: str) -> Dict[str, Any]:
    lower = objective.lower()
    if "executive" in lower or "quarterly" in lower or "review" in lower:
        return TASK_TEMPLATES[1]
    if "incident" in lower or "postmortem" in lower or "retro" in lower:
        return TASK_TEMPLATES[2]
    return TASK_TEMPLATES[0]
